"""Daily rebuild of the e-commerce analytics: ETL -> dbt -> exports -> reports.

Each step is an idempotent CLI command of the project, so the DAG only
orchestrates: retries, ordering and failure isolation live here, business
logic stays in Python/SQL/dbt and is covered by the project's tests.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_DIR = os.environ.get("ECOMMERCE_PROJECT_DIR", "/opt/project")
MARTS_DB = f"{PROJECT_DIR}/data/marts/ecommerce.duckdb"

default_args = {
    "owner": "analytics",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "execution_timeout": timedelta(hours=1),
}

with DAG(
    dag_id="ecommerce_analytics_pipeline",
    description="ETL -> dbt build (models + data tests) -> BI exports -> reports",
    start_date=datetime(2026, 1, 1),
    schedule="0 6 * * *",
    catchup=False,
    max_active_runs=1,
    default_args=default_args,
    tags=["ecommerce", "dbt", "duckdb"],
) as dag:
    run_etl = BashOperator(
        task_id="run_etl",
        bash_command=f"cd {PROJECT_DIR} && python scripts/run_etl.py",
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        doc_md="Builds staging and marts and runs dbt data tests; a failed test stops the DAG.",
        bash_command=f"cd {PROJECT_DIR}/dbt && dbt build --profiles-dir .",
        env={"DBT_DUCKDB_PATH": MARTS_DB},
        append_env=True,
    )

    export_marts = BashOperator(
        task_id="export_marts",
        bash_command=f"cd {PROJECT_DIR} && python scripts/export_marts.py",
    )

    train_propensity_model = BashOperator(
        task_id="train_propensity_model",
        bash_command=f"cd {PROJECT_DIR} && python scripts/train_propensity_model.py",
    )

    generate_reports = BashOperator(
        task_id="generate_reports",
        bash_command=f"cd {PROJECT_DIR} && python scripts/generate_reports.py",
    )

    export_for_datalens = BashOperator(
        task_id="export_for_datalens",
        bash_command=f"cd {PROJECT_DIR} && python scripts/export_for_datalens.py",
    )

    run_etl >> dbt_build >> export_marts
    export_marts >> [train_propensity_model, generate_reports]
    train_propensity_model >> export_for_datalens
