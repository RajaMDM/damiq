"""
DAMIQ FastAPI runtime.

Each Pantheon stage exposes a small HTTP surface. The API is intentionally
minimal — it's a wrapper over the same Python entrypoints used by the CLI
and MCP server.

Run:
    pip install fastapi uvicorn
    uvicorn runtimes.api.main:app --reload --port 8080

Endpoints:
    GET  /health
    POST /hermes/map        — propose schema mapping
    POST /vesta/profile     — profile a record set
    POST /vesta/anomaly     — anomaly-detect a record set
    POST /hephaestus/run    — run mastering on the pre-wired asset demo

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

try:
    from fastapi import FastAPI, HTTPException
    from pydantic import BaseModel, Field
except ImportError as exc:
    raise RuntimeError(
        "FastAPI required. Install: pip install fastapi uvicorn"
    ) from exc


from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)

app = FastAPI(
    title="D.A.M.I.M.I.Q. API",
    description="Modular Data Architecture for MDM, Integration, Migration, & Intelligence Quality",
    version="0.1.0",
)


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "service": "damiq", "version": "0.1.0"}


# ---------------------------------------------------------------------------
# HERMES — schema mapping
# ---------------------------------------------------------------------------


class HermesMapRequest(BaseModel):
    domain: str = Field(..., description="Canonical domain (e.g. 'asset')")
    source_columns: list[str] = Field(..., min_length=1)
    sample_values: dict[str, list[str]] | None = None


@app.post("/hermes/map")
def hermes_map(req: HermesMapRequest) -> dict[str, Any]:
    from hermes.working.semantic_schema_mapper import SemanticSchemaMapper  # noqa: E402
    try:
        mapper = SemanticSchemaMapper(canonical_domain=req.domain)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    proposal = mapper.propose_mapping(
        source_columns=req.source_columns,
        sample_values=req.sample_values,
    )
    return proposal.to_dict()


# ---------------------------------------------------------------------------
# VESTA — profile + anomaly
# ---------------------------------------------------------------------------


class VestaProfileRequest(BaseModel):
    records: list[dict[str, Any]]


@app.post("/vesta/profile")
def vesta_profile(req: VestaProfileRequest) -> dict[str, Any]:
    from vesta.working.profiler import profile_records  # noqa: E402
    report = profile_records(req.records)
    return {
        "record_count": report.record_count,
        "columns": [
            {
                "name": c.name,
                "completeness": round(c.completeness, 4),
                "cardinality": c.cardinality,
                "inferred_type": c.inferred_type,
                "top_values": c.top_values,
                "min": c.min_value,
                "max": c.max_value,
            }
            for c in report.columns
        ],
    }


class VestaAnomalyRequest(BaseModel):
    records: list[dict[str, Any]]
    contamination: float = 0.05
    record_id_field: str | None = None


@app.post("/vesta/anomaly")
def vesta_anomaly(req: VestaAnomalyRequest) -> dict[str, Any]:
    from vesta.working.anomaly_detector import AnomalyDetector  # noqa: E402
    if not req.records:
        raise HTTPException(400, "records is empty")
    id_field = req.record_id_field or list(req.records[0].keys())[0]
    det = AnomalyDetector(contamination=req.contamination)
    hits = det.fit_score(req.records, record_id_field=id_field)
    return {"hits": [h.__dict__ for h in hits]}


# ---------------------------------------------------------------------------
# HEPHAESTUS — mastering on the wired-up asset demo
# ---------------------------------------------------------------------------


class HephaestusRunRequest(BaseModel):
    domain: str = "asset"


@app.post("/hephaestus/run")
def hephaestus_run(req: HephaestusRunRequest) -> dict[str, Any]:
    if req.domain != "asset":
        raise HTTPException(400, "Only 'asset' is pre-wired in this demo endpoint")
    from hermes.working.ingestion_pipeline import run_asset_demo  # noqa: E402
    from hephaestus.working.pipeline import MasteringPipeline  # noqa: E402

    canonical_records = run_asset_demo()
    records = [r.canonical for r in canonical_records]
    sources = [r.source_system for r in canonical_records]
    record_ids = [r.source_record_id for r in canonical_records]

    pipeline = MasteringPipeline(domain="asset")
    result = pipeline.run(records, sources=sources, record_ids=record_ids)
    return {
        "summary": {
            "input_records": result.input_record_count,
            "candidate_pairs": result.candidate_pair_count,
            "auto_match": result.auto_match_count,
            "review": result.review_count,
            "auto_non_match": result.auto_non_match_count,
            "cluster_count": result.cluster_count,
        },
        "golden_records": [g.to_dict() for g in result.golden_records],
    }
