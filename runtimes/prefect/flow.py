"""
DAMIQ Prefect flow — pre-wired asset demo.

Run:
    pip install prefect
    python -m runtimes.prefect.flow

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

try:
    from prefect import flow, task
except ImportError as exc:
    raise RuntimeError("Prefect required. pip install prefect") from exc


@task
def hermes_ingest():
    from hermes.working.ingestion_pipeline import run_asset_demo
    return run_asset_demo()


@task
def vesta_profile(canonical_records):
    from vesta.working.profiler import profile_records
    records = [r.canonical for r in canonical_records]
    return profile_records(records)


@task
def hephaestus_master(canonical_records):
    from hephaestus.working.pipeline import MasteringPipeline
    records = [r.canonical for r in canonical_records]
    sources = [r.source_system for r in canonical_records]
    record_ids = [r.source_record_id for r in canonical_records]
    pipeline = MasteringPipeline(domain="asset")
    return pipeline.run(records, sources=sources, record_ids=record_ids)


@flow(name="damiq_asset_master")
def damiq_asset_master_flow():
    cr = hermes_ingest()
    profile = vesta_profile(cr)
    result = hephaestus_master(cr)
    print(f"profile.record_count={profile.record_count}")
    print(f"golden_records={len(result.golden_records)}")
    print(f"review_queue={result.review_count}")
    return result


if __name__ == "__main__":
    damiq_asset_master_flow()
