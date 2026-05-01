"""
HEPHAESTUS blocking — generates candidate pairs for matching.

Strategy: embedding-based primary blocker + deterministic-key fallback. The
union of both blockers is the candidate set fed to the matcher.

Why: pure deterministic blocking misses fuzzy matches; pure embedding blocking
can miss exact-key matches when the textual context is sparse. Combining both
gives high recall without exploding the candidate set.

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Optional

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


@dataclass
class CandidatePair:
    a_index: int
    b_index: int
    blocker: str  # which blocker emitted this pair


# ---------------------------------------------------------------------------
# Embedding blocker
# ---------------------------------------------------------------------------


def _load_st():
    try:
        from sentence_transformers import SentenceTransformer  # type: ignore
        return SentenceTransformer
    except ImportError as exc:
        raise RuntimeError("sentence-transformers required") from exc


def _load_nn():
    try:
        from sklearn.neighbors import NearestNeighbors  # type: ignore
        return NearestNeighbors
    except ImportError as exc:
        raise RuntimeError("scikit-learn required") from exc


class EmbeddingBlocker:
    """Compute K nearest neighbors for each record in embedding space."""

    def __init__(
        self,
        block_text_fn,  # callable: dict -> str
        top_k: int = 5,
        model_name: str = "all-MiniLM-L6-v2",
    ) -> None:
        self.block_text_fn = block_text_fn
        self.top_k = top_k
        self.model_name = model_name
        self._model = None

    def block(self, records: list[dict[str, Any]]) -> list[CandidatePair]:
        if len(records) < 2:
            return []
        ST = _load_st()
        NN = _load_nn()
        if self._model is None:
            self._model = ST(self.model_name)

        texts = [self.block_text_fn(r) or "<empty>" for r in records]
        embeddings = self._model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        k = min(self.top_k + 1, len(records))  # +1 because record 0 is itself
        nn = NN(n_neighbors=k, metric="cosine").fit(embeddings)
        _, indices = nn.kneighbors(embeddings)

        seen: set[tuple[int, int]] = set()
        pairs: list[CandidatePair] = []
        for i, neighbors in enumerate(indices):
            for j in neighbors:
                if i == j:
                    continue
                key = (i, int(j)) if i < j else (int(j), i)
                if key in seen:
                    continue
                seen.add(key)
                pairs.append(CandidatePair(a_index=key[0], b_index=key[1], blocker="embedding"))
        logger.info("embedding blocker emitted %d candidate pairs from %d records",
                    len(pairs), len(records))
        return pairs


# ---------------------------------------------------------------------------
# Deterministic-key blocker
# ---------------------------------------------------------------------------


class DeterministicBlocker:
    """Group by an exact-match key derived from records; pair within groups."""

    def __init__(self, key_fn, blocker_name: str = "deterministic") -> None:
        self.key_fn = key_fn
        self.blocker_name = blocker_name

    def block(self, records: list[dict[str, Any]]) -> list[CandidatePair]:
        groups: dict[str, list[int]] = defaultdict(list)
        for i, r in enumerate(records):
            key = self.key_fn(r)
            if not key:
                continue
            groups[str(key).strip().lower()].append(i)

        pairs: list[CandidatePair] = []
        for indices in groups.values():
            if len(indices) < 2:
                continue
            for a in range(len(indices)):
                for b in range(a + 1, len(indices)):
                    pairs.append(
                        CandidatePair(a_index=indices[a], b_index=indices[b], blocker=self.blocker_name)
                    )
        logger.info("%s blocker emitted %d candidate pairs (%d non-trivial groups)",
                    self.blocker_name, len(pairs),
                    sum(1 for v in groups.values() if len(v) > 1))
        return pairs


# ---------------------------------------------------------------------------
# Composite — union the candidate sets
# ---------------------------------------------------------------------------


def union_pairs(*pair_lists: Iterable[CandidatePair]) -> list[CandidatePair]:
    seen: dict[tuple[int, int], CandidatePair] = {}
    for pairs in pair_lists:
        for p in pairs:
            key = (p.a_index, p.b_index) if p.a_index < p.b_index else (p.b_index, p.a_index)
            if key not in seen:
                seen[key] = CandidatePair(a_index=key[0], b_index=key[1], blocker=p.blocker)
            else:
                # accumulate blocker labels
                existing = seen[key]
                if p.blocker not in existing.blocker:
                    existing.blocker = f"{existing.blocker}+{p.blocker}"
    return list(seen.values())


# ---------------------------------------------------------------------------
# Convenience: pre-wired blockers for the asset domain
# ---------------------------------------------------------------------------


def _asset_block_text(r: dict[str, Any]) -> str:
    """Compose a blocking text from likely identifying fields."""
    parts = [
        r.get("name") or "",
        r.get("manufacturer") or "",
        r.get("model_number") or "",
        r.get("asset_type") or "",
        r.get("serial_number") or "",
    ]
    return " | ".join(str(p) for p in parts if p)


def _asset_serial_key(r: dict[str, Any]) -> str:
    val = r.get("serial_number") or ""
    return val.replace("-", "").replace(" ", "").upper()


def block_assets(records: list[dict[str, Any]], top_k: int = 5) -> list[CandidatePair]:
    """Run the asset domain's combined blocker."""
    embed = EmbeddingBlocker(block_text_fn=_asset_block_text, top_k=top_k)
    serial = DeterministicBlocker(key_fn=_asset_serial_key, blocker_name="serial_exact")
    return union_pairs(embed.block(records), serial.block(records))


def main(argv: Optional[list[str]] = None) -> int:
    p = argparse.ArgumentParser(description="HEPHAESTUS blocker (asset domain)")
    p.add_argument("--domain", default="asset")
    p.add_argument("--top-k", type=int, default=5)
    args = p.parse_args(argv)

    if args.domain != "asset":
        print("Only the asset domain is pre-wired in this CLI.")
        return 1

    # quick demo: load asset CSVs through HERMES, then block
    sys.path.insert(0, str(_REPO_ROOT))
    from hermes.working.ingestion_pipeline import run_asset_demo  # noqa: E402
    canonical_records = [r.canonical for r in run_asset_demo()]
    pairs = block_assets(canonical_records, top_k=args.top_k)
    print(f"\nGenerated {len(pairs)} candidate pairs from {len(canonical_records)} records.\n")
    for cp in pairs[:30]:
        a = canonical_records[cp.a_index].get("name") or canonical_records[cp.a_index].get("asset_tag")
        b = canonical_records[cp.b_index].get("name") or canonical_records[cp.b_index].get("asset_tag")
        print(f"  [{cp.blocker:>22}]  {a!s:.50}  ⟷  {b!s:.50}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
