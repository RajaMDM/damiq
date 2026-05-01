"""
HERMES ingestion pipeline.

End-to-end flow for one source:
    1. Connector pulls raw records.
    2. Schema mapper proposes the source-column-to-canonical-field mapping
       (cached per source).
    3. Coercion functions translate per-field values where needed.
    4. Output is a list of dicts ready to feed VESTA.

Note: this stage produces *canonical-shaped* dicts, not validated pydantic
instances. Validation is VESTA's responsibility — separation of concerns.

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from hermes.working.source_connector import BaseConnector, csv_connector  # noqa: E402
from hermes.working.semantic_schema_mapper import (  # noqa: E402
    MappingProposal,
    SemanticSchemaMapper,
)
from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Lightweight built-in coercions — deterministic, NO LLM
# ---------------------------------------------------------------------------


def _normalize_phone(value: Any) -> Optional[str]:
    if value is None or value == "":
        return None
    return "".join(ch for ch in str(value) if ch.isdigit() or ch == "+")


def _normalize_country(value: Any) -> Optional[str]:
    """Map 'UK', 'United Kingdom', 'GB', 'GBR' -> 'GB' etc. Lightweight."""
    if value is None or value == "":
        return None
    v = str(value).strip().upper()
    aliases = {
        "USA": "US", "UNITED STATES": "US", "UNITED STATES OF AMERICA": "US",
        "UK": "GB", "UNITED KINGDOM": "GB", "GBR": "GB", "GREAT BRITAIN": "GB",
        "DEU": "DE", "GERMANY": "DE",
        "UAE": "AE", "UNITED ARAB EMIRATES": "AE",
        "FRA": "FR", "FRANCE": "FR",
    }
    return aliases.get(v, v[:2] if len(v) >= 2 else v)


COERCION_REGISTRY: dict[str, callable] = {
    "phone": _normalize_phone,
    "contact_phone": _normalize_phone,
    "work_phone": _normalize_phone,
    "country": _normalize_country,
}


def _coerce_value(field_name: str, raw_value: Any) -> Any:
    coercer = COERCION_REGISTRY.get(field_name)
    if coercer is None:
        if raw_value == "":
            return None
        return raw_value
    return coercer(raw_value)


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------


@dataclass
class CanonicalRecord:
    """Output of HERMES — a canonical-shaped dict + provenance."""

    domain: str
    source_system: str
    source_record_id: str
    canonical: dict[str, Any]
    unmapped_source_fields: dict[str, Any]


class IngestionPipeline:
    """
    Wire one connector through schema mapping + coercion to canonical shape.

    The pipeline is constructed per-source; in a real deployment you'd run
    one pipeline per source per cycle.
    """

    def __init__(self, connector: BaseConnector, domain: str) -> None:
        self.connector = connector
        self.domain = domain
        self.mapper = SemanticSchemaMapper(canonical_domain=domain)
        self._mapping: Optional[dict[str, str]] = None  # source -> canonical
        self._proposal: Optional[MappingProposal] = None

    # ----- discovery -----

    def discover_mapping(self, sample_records: int = 3) -> MappingProposal:
        """Run the AI mapper against the connector's first N records."""
        sample_payloads: list[dict] = []
        for i, rec in enumerate(self.connector.stream()):
            if i >= sample_records:
                break
            sample_payloads.append(rec.payload)
        if not sample_payloads:
            raise RuntimeError(
                f"connector {self.connector.source_system} produced zero records"
            )
        columns = list(sample_payloads[0].keys())
        sample_values = {
            col: [str(p.get(col, "")) for p in sample_payloads] for col in columns
        }
        proposal = self.mapper.propose_mapping(source_columns=columns, sample_values=sample_values)
        self._proposal = proposal
        self._mapping = {m.source: m.target for m in proposal.mappings if m.target is not None}
        logger.info(
            "discovered mapping for %s: %d fields mapped, %d unmapped",
            self.connector.source_system,
            len(self._mapping),
            len(proposal.unmapped_source_columns),
        )
        return proposal

    # ----- streaming -----

    def stream_canonical(self) -> list[CanonicalRecord]:
        """
        Run the connector end-to-end and emit canonical-shaped records.

        Streaming-friendly in shape; returns a list here for ease of demo
        consumption. In production, yield instead.
        """
        if self._mapping is None:
            self.discover_mapping()
        assert self._mapping is not None
        out: list[CanonicalRecord] = []
        for rec in self.connector.stream():
            canonical: dict[str, Any] = {}
            unmapped: dict[str, Any] = {}
            for src_col, src_val in rec.payload.items():
                target = self._mapping.get(src_col)
                if target is None:
                    if src_val not in (None, ""):
                        unmapped[src_col] = src_val
                    continue
                canonical[target] = _coerce_value(target, src_val)
            out.append(
                CanonicalRecord(
                    domain=self.domain,
                    source_system=rec.source_system,
                    source_record_id=rec.source_record_id,
                    canonical=canonical,
                    unmapped_source_fields=unmapped,
                )
            )
        logger.info("ingested %d records from %s", len(out), self.connector.source_system)
        return out


# ---------------------------------------------------------------------------
# Pre-wired demo for the asset domain
# ---------------------------------------------------------------------------


_ASSET_SOURCES = [
    {"system": "helix_cmms", "csv": "shared/sample_data/asset__helix_cmms.csv", "id": ["asset_no"]},
    {"system": "brightline_scada", "csv": "shared/sample_data/asset__brightline_scada.csv", "id": ["tag_id"]},
    {"system": "stratamatter_erp", "csv": "shared/sample_data/asset__stratamatter_erp.csv", "id": ["erp_asset_id"]},
]


def run_asset_demo() -> list[CanonicalRecord]:
    """Wire all three asset sources through HERMES, return the union."""
    all_records: list[CanonicalRecord] = []
    for src in _ASSET_SOURCES:
        connector = csv_connector(src["system"], _REPO_ROOT / src["csv"], src["id"])
        pipeline = IngestionPipeline(connector=connector, domain="asset")
        all_records.extend(pipeline.stream_canonical())
    logger.info("HERMES emitted %d canonical asset records across %d sources",
                len(all_records), len(_ASSET_SOURCES))
    return all_records


def main(argv: Optional[list[str]] = None) -> int:
    p = argparse.ArgumentParser(description="HERMES ingestion pipeline")
    p.add_argument("--domain", default="asset", help="Domain to ingest (currently only 'asset' has a pre-wired demo)")
    p.add_argument("--output", default=None, help="Write canonical records to JSON")
    args = p.parse_args(argv)

    if args.domain != "asset":
        logger.warning("only 'asset' is pre-wired; building a per-domain harness is your homework")
        return 1

    records = run_asset_demo()
    payload = json.dumps([r.__dict__ for r in records], indent=2, default=str)
    if args.output:
        Path(args.output).write_text(payload, encoding="utf-8")
        logger.info("wrote %d canonical records to %s", len(records), args.output)
    else:
        print(payload[:4000])  # truncate for sanity
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
