# Demo — Orchestrated daily (Apache Airflow)

10 minutes. Demonstrates running DAMIQ as a scheduled Airflow DAG.

## Setup

1. Install Airflow (a minimal local install):
   ```bash
   pip install apache-airflow
   export AIRFLOW_HOME=$(pwd)/.airflow
   airflow standalone
   ```

   Airflow opens at http://localhost:8080.

2. Drop the DAMIQ DAG file into Airflow's `dags/` folder:
   ```bash
   ln -s $(pwd)/runtimes/airflow/dag.py $AIRFLOW_HOME/dags/damiq_dag.py
   ```

3. Refresh the Airflow UI. The `damiq_asset_master` DAG should appear.

## Walkthrough

1. Click into `damiq_asset_master`.
2. See the three tasks: `hermes_ingest` → `vesta_profile` → `hephaestus_master`.
3. Trigger a manual run.
4. Watch each task complete; click into a task to see its log.

## What this demonstrates

DAMIQ runs natively in Airflow. No special integration. No custom operators. The DAG file uses the same Python entrypoints as the CLI and MCP server — one source of truth.

For Prefect, the equivalent is `runtimes/prefect/flow.py`; for Dagster, `runtimes/dagster/assets.py`.
