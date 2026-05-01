"""
Semantic Schema Mapper — HERMES's AI-driven source-to-canonical column mapper.

Given a source's column names (and optionally sample values), proposes which
canonical domain field each column maps to, with a confidence score per mapping.

Implementation
--------------
- sentence-transformers `all-MiniLM-L6-v2` for column-name + sample-value embeddings.
- Cosine similarity matrix between source columns and canonical fields.
- Greedy one-to-one assignment with a confidence threshold; below-threshold
  columns surface for human review.

Why this approach
-----------------
- String distance fails on synonyms (`asset_no` vs `tag_id` mean the same thing
  but share zero characters). Embeddings catch them.
- Embeddings + sample values catch semantic mismatches that name-only
  embeddings miss (e.g. a column called `code` whose values look like emails).
- Greedy assignment with threshold avoids forcing every column to map.

Alternatives considered
-----------------------
- LLM-based mapping (Claude, GPT): higher quality, but adds API cost, latency,
  and a network dependency. Use as a fallback, not as the default.
- Pure string distance (Jaro-Winkler, Levenshtein): cheap and fast but blind
  to synonyms. Useful as a tie-breaker, not as the primary signal.
- Trained classifier per domain: best accuracy, but requires labeled data
  and per-domain training infrastructure. Future work.

Usage
-----
    >>> mapper = SemanticSchemaMapper(canonical_domain="asset")
    >>> proposal = mapper.propose_mapping(
    ...     source_columns=["asset_no", "serial_num", "site_code"],
    ...     sample_values={"asset_no": ["HF-PMP-00412"], "serial_num": ["SN-BLR-2021-9912"]}
    ... )
    >>> proposal.mappings
    [Mapping(source='asset_no', target='asset_tag', confidence=0.78), ...]

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

# Make sibling packages importable when running as a script.
_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.domain_model import DOMAIN_REGISTRY  # noqa: E402
from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Lazy import of sentence_transformers — keep module importable without it
# ---------------------------------------------------------------------------


def _load_model(model_name: str = "all-MiniLM-L6-v2"):
    """Load a sentence-transformers model. Lazy-imported so the rest of the
    module is usable in environments without the heavy ML dependency installed.
    """
    try:
        from sentence_transformers import SentenceTransformer  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "sentence-transformers is required for SemanticSchemaMapper. "
            "Install with: pip install sentence-transformers"
        ) from exc
    logger.info("loading sentence-transformers model %s", model_name)
    return SentenceTransformer(model_name)


# ---------------------------------------------------------------------------
# Data shapes
# ---------------------------------------------------------------------------


@dataclass
class Mapping:
    """A single proposed source → canonical mapping."""

    source: str
    target: Optional[str]
    confidence: float
    needs_review: bool = False


@dataclass
class MappingProposal:
    """Output of `propose_mapping` — the full proposal for a source schema."""

    domain: str
    source_columns: list[str]
    canonical_fields: list[str]
    mappings: list[Mapping] = field(default_factory=list)
    unmapped_source_columns: list[str] = field(default_factory=list)
    unmapped_canonical_fields: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "domain": self.domain,
            "source_columns": self.source_columns,
            "canonical_fields": self.canonical_fields,
            "mappings": [m.__dict__ for m in self.mappings],
            "unmapped_source_columns": self.unmapped_source_columns,
            "unmapped_canonical_fields": self.unmapped_canonical_fields,
        }


# ---------------------------------------------------------------------------
# The mapper
# ---------------------------------------------------------------------------


class SemanticSchemaMapper:
    """
    AI-driven schema mapper. One instance per canonical domain.

    Caches the canonical-field embeddings on construction; only source-column
    embeddings need to be computed per call.
    """

    DEFAULT_THRESHOLD = 0.45  # below this, mapping is flagged for review

    def __init__(
        self,
        canonical_domain: str,
        model_name: str = "all-MiniLM-L6-v2",
        confidence_threshold: float = DEFAULT_THRESHOLD,
    ) -> None:
        if canonical_domain not in DOMAIN_REGISTRY:
            raise ValueError(
                f"unknown domain '{canonical_domain}'. "
                f"Known: {sorted(DOMAIN_REGISTRY.keys())}"
            )
        self.domain = canonical_domain
        self.model_name = model_name
        self.threshold = confidence_threshold
        self._model = None  # lazy
        self._canonical_fields = self._extract_canonical_fields(canonical_domain)
        self._canonical_embeddings = None  # lazy

    @staticmethod
    def _extract_canonical_fields(domain: str) -> list[str]:
        """Pull the field names from the pydantic canonical model."""
        model_cls = DOMAIN_REGISTRY[domain]
        # Skip metadata + nested complex types from the top-level mapping target.
        skip = {"metadata", "additional_addresses", "attributes"}
        return [name for name in model_cls.model_fields.keys() if name not in skip]

    def _ensure_model(self) -> None:
        if self._model is None:
            self._model = _load_model(self.model_name)
            self._canonical_embeddings = self._model.encode(
                [self._field_text(f) for f in self._canonical_fields],
                convert_to_numpy=True,
                show_progress_bar=False,
            )

    @staticmethod
    def _field_text(field_name: str) -> str:
        """Turn a snake_case field name into a more semantic phrase for embedding."""
        return field_name.replace("_", " ")

    @staticmethod
    def _column_text(column_name: str, sample_values: Optional[list[str]] = None) -> str:
        """Build a semantic representation of a source column for embedding."""
        text = column_name.replace("_", " ").replace("-", " ")
        if sample_values:
            cleaned = [str(v) for v in sample_values if v not in (None, "")][:3]
            if cleaned:
                text = f"{text} | examples: {', '.join(cleaned)}"
        return text

    def propose_mapping(
        self,
        source_columns: list[str],
        sample_values: Optional[dict[str, list[str]]] = None,
    ) -> MappingProposal:
        """
        Propose a mapping from source columns to canonical fields.

        Args:
            source_columns: List of column names from the source.
            sample_values: Optional dict mapping each source column to a list
                of sample values (used to enrich embedding context).

        Returns:
            MappingProposal containing per-column mappings, confidences, and
            lists of unmapped source columns and unmapped canonical fields.
        """
        self._ensure_model()
        sample_values = sample_values or {}

        from numpy import ndarray  # late import; only needed here
        import numpy as np

        source_texts = [self._column_text(c, sample_values.get(c)) for c in source_columns]
        source_embeddings: ndarray = self._model.encode(
            source_texts, convert_to_numpy=True, show_progress_bar=False
        )

        # Cosine similarity matrix [len(source) x len(canonical)]
        sim = self._cosine_matrix(source_embeddings, self._canonical_embeddings)

        # Greedy one-to-one assignment: for each source column, pick its best
        # canonical field that hasn't already been claimed by a higher-scoring
        # source column. This avoids the global Hungarian assignment cost
        # while staying deterministic.
        proposal = MappingProposal(
            domain=self.domain,
            source_columns=list(source_columns),
            canonical_fields=list(self._canonical_fields),
        )
        # Sort source columns by their max-similarity score, descending
        max_per_source = sim.max(axis=1)
        order = np.argsort(-max_per_source)
        claimed: set[int] = set()
        for i in order:
            ranked_canonical_idx = np.argsort(-sim[i])
            chosen: Optional[int] = None
            for j in ranked_canonical_idx:
                if j not in claimed:
                    chosen = int(j)
                    break
            if chosen is None:
                proposal.mappings.append(
                    Mapping(source=source_columns[i], target=None, confidence=0.0, needs_review=True)
                )
                continue
            score = float(sim[i, chosen])
            target = self._canonical_fields[chosen] if score >= self.threshold else None
            if target is not None:
                claimed.add(chosen)
            proposal.mappings.append(
                Mapping(
                    source=source_columns[i],
                    target=target,
                    confidence=score,
                    needs_review=target is None or score < self.threshold + 0.10,
                )
            )

        # Restore ordering by source column input order for human readability
        order_map = {c: i for i, c in enumerate(source_columns)}
        proposal.mappings.sort(key=lambda m: order_map[m.source])

        proposal.unmapped_source_columns = [m.source for m in proposal.mappings if m.target is None]
        mapped_targets = {m.target for m in proposal.mappings if m.target is not None}
        proposal.unmapped_canonical_fields = [
            f for f in self._canonical_fields if f not in mapped_targets
        ]
        logger.info(
            "domain=%s mapped=%d/%d below_threshold=%d",
            self.domain,
            len(mapped_targets),
            len(source_columns),
            sum(1 for m in proposal.mappings if m.needs_review),
        )
        return proposal

    @staticmethod
    def _cosine_matrix(a, b):
        """Cosine similarity matrix between two embedding sets."""
        import numpy as np

        a_norm = a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-12)
        b_norm = b / (np.linalg.norm(b, axis=1, keepdims=True) + 1e-12)
        return a_norm @ b_norm.T


# ---------------------------------------------------------------------------
# Convenience: load a CSV's header + sample, propose mapping, print as JSON
# ---------------------------------------------------------------------------


def map_csv_file(csv_path: Path, domain: str, sample_rows: int = 3) -> MappingProposal:
    """Load a CSV, sample rows, and propose a mapping. Convenience for CLI use."""
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = []
        for i, row in enumerate(reader):
            if i >= sample_rows:
                break
            rows.append(row)
        columns = reader.fieldnames or []

    sample_values = {col: [row.get(col, "") for row in rows] for col in columns}
    mapper = SemanticSchemaMapper(canonical_domain=domain)
    return mapper.propose_mapping(source_columns=list(columns), sample_values=sample_values)


def main(argv: Optional[list[str]] = None) -> int:
    p = argparse.ArgumentParser(description="HERMES Semantic Schema Mapper")
    p.add_argument("--source", required=True, help="Path to source CSV")
    p.add_argument(
        "--domain",
        required=True,
        choices=sorted(DOMAIN_REGISTRY.keys()),
        help="Canonical domain to map onto",
    )
    p.add_argument("--samples", type=int, default=3, help="Number of sample rows to read")
    p.add_argument("--output", default=None, help="Write JSON proposal to this path (else stdout)")
    args = p.parse_args(argv)

    proposal = map_csv_file(Path(args.source), domain=args.domain, sample_rows=args.samples)
    payload = json.dumps(proposal.to_dict(), indent=2)
    if args.output:
        Path(args.output).write_text(payload, encoding="utf-8")
        logger.info("wrote proposal to %s", args.output)
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
