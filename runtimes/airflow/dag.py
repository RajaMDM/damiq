"""
DAMIQ Airflow DAG — pre-wired asset demo.

Drop this file into your Airflow `dags/` folder. The DAG runs the full
HERMES → VESTA → HEPHAESTUS pipeline on a daily schedule.

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

from datetime import datetime, timedelta

try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator
except ImportError as exc:
    raise RuntimeError("Apache Airflow required. pip install apache-airflow") from exc


def _run_hermes(**_):
    from hermes.working.ingestion_pipeline import run_asset_demo
    canonical_records = run_asset_demo()
    return len(canonical_records)


def _run_vesta(**context):
    from vesta.working.profiler import profile_records
    from hermes.working.ingestion_pipeline import run_asset_demo
    canonical_records = run_asset_demo()
    records = [r.canonical for r in canonical_records]
    report = profile_records(records)
    return report.record_count


def _run_hephaestus(**context):
    from hermes.working.ingestion_pipeline import run_asset_demo
    from hephaestus.working.pipeline import MasteringPipeline
    canonical_records = run_asset_demo()
    records = [r.canonical for r in canonical_records]
    sources = [r.source_system for r in canonical_records]
    record_ids = [r.source_record_id for r in canonical_records]
    pipeline = MasteringPipeline(domain="asset")
    result = pipeline.run(records, sources=sources, record_ids=record_ids)
    return len(result.golden_records)


default_args = {
    "owner": "data-platform",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="damiq_asset_master",
    description="DAMIQ asset domain mastering pipeline",
    start_date=datetime(2026, 1, 1),
    schedule_interval="0 2 * * *",
    catchup=False,
    default_args=default_args,
    tags=["damiq", "mdm", "asset"],
) as dag:
    t_hermes = PythonOperator(task_id="hermes_ingest", python_callable=_run_hermes)
    t_vesta = PythonOperator(task_id="vesta_profile", python_callable=_run_vesta)
    t_heph = PythonOperator(task_id="hephaestus_master", python_callable=_run_hephaestus)
    t_hermes >> t_vesta >> t_heph
