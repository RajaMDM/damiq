"""
DAMIQ Dagster asset graph — software-defined assets per Pantheon stage.

Run:
    pip install dagster dagster-webserver
    dagster dev -f runtimes/dagster/assets.py

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

try:
    from dagster import Definitions, asset
except ImportError as exc:
    raise RuntimeError("Dagster required. pip install dagster dagster-webserver") from exc


@asset
def hermes_canonical_records():
    """HERMES: ingest source CSVs and produce canonical-shaped records."""
    from hermes.working.ingestion_pipeline import run_asset_demo
    return run_asset_demo()


@asset
def vesta_profile(hermes_canonical_records):
    """VESTA: profile the canonical records."""
    from vesta.working.profiler import profile_records
    records = [r.canonical for r in hermes_canonical_records]
    return profile_records(records)


@asset
def hephaestus_golden_records(hermes_canonical_records):
    """HEPHAESTUS: master records into golden records."""
    from hephaestus.working.pipeline import MasteringPipeline
    records = [r.canonical for r in hermes_canonical_records]
    sources = [r.source_system for r in hermes_canonical_records]
    record_ids = [r.source_record_id for r in hermes_canonical_records]
    pipeline = MasteringPipeline(domain="asset")
    return pipeline.run(records, sources=sources, record_ids=record_ids)


defs = Definitions(assets=[hermes_canonical_records, vesta_profile, hephaestus_golden_records])
