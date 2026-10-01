"""DAG integrity: imports without errors and keeps the intended task order."""

from pathlib import Path

import pytest

pytest.importorskip("airflow")

from airflow.models import DagBag  # noqa: E402

DAGS_DIR = Path(__file__).resolve().parents[1] / "orchestration" / "dags"


@pytest.fixture(scope="module")
def dag():
    bag = DagBag(dag_folder=str(DAGS_DIR), include_examples=False)
    assert bag.import_errors == {}
    # bag.dags, not bag.get_dag(): get_dag() queries the Airflow metadata DB.
    return bag.dags["ecommerce_analytics_pipeline"]


def test_dag_has_expected_tasks(dag) -> None:
    assert set(dag.task_ids) == {
        "run_etl",
        "dbt_build",
        "export_marts",
        "train_propensity_model",
        "generate_reports",
        "export_for_datalens",
    }


def test_dbt_runs_after_etl_and_before_exports(dag) -> None:
    assert dag.get_task("dbt_build").upstream_task_ids == {"run_etl"}
    assert dag.get_task("export_marts").upstream_task_ids == {"dbt_build"}
    assert dag.get_task("export_for_datalens").upstream_task_ids == {"train_propensity_model"}


def test_dag_does_not_backfill_and_retries(dag) -> None:
    assert dag.catchup is False
    assert dag.max_active_runs == 1
    assert all(task.retries == 2 for task in dag.tasks)
