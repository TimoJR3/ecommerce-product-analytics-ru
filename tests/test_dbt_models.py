"""dbt models must reproduce the SQL-script marts exactly and pass their data tests."""

from pathlib import Path

import duckdb
import pandas as pd
import pytest

from ecommerce_analytics.build_marts import build_marts

dbt_main = pytest.importorskip("dbt.cli.main")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DBT_DIR = PROJECT_ROOT / "dbt"
FIXTURE = DBT_DIR / "fixtures" / "sample_events.csv"
COMPARED_TABLES = [
    "fct_sessions",
    "mart_funnel_daily",
    "mart_retention",
    "mart_product_conversion",
    "mart_kpi_daily",
    "mart_ordered_funnel_daily",
    "mart_repeat_purchase",
    "mart_user_segments",
    "mart_user_segment_summary",
    "mart_ordered_product_funnel",
]


def _run_dbt(command: str, events_path: Path, database: Path, monkeypatch) -> None:
    monkeypatch.setenv("DBT_DUCKDB_PATH", database.as_posix())
    result = dbt_main.dbtRunner().invoke(
        [
            command,
            "--project-dir",
            str(DBT_DIR),
            "--profiles-dir",
            str(DBT_DIR),
            "--target-path",
            str(database.parent / "dbt_target"),
            "--vars",
            f"{{events_path: '{events_path.as_posix()}'}}",
            "--quiet",
        ]
    )
    assert result.success, result.exception


def _sorted_frame(connection: duckdb.DuckDBPyConnection, table: str) -> pd.DataFrame:
    frame = connection.sql(f"SELECT * FROM {table}").df()
    return frame.sort_values(list(frame.columns)).reset_index(drop=True)


def test_dbt_build_matches_sql_scripts(tmp_path: Path, monkeypatch) -> None:
    events_parquet = tmp_path / "events_clean.parquet"
    pd.read_csv(FIXTURE, parse_dates=["event_time"]).to_parquet(events_parquet, index=False)

    scripts_db = build_marts(
        events_parquet=events_parquet,
        database_path=tmp_path / "scripts.duckdb",
        marts_dir=tmp_path / "marts",
    )
    dbt_db = tmp_path / "dbt.duckdb"
    _run_dbt("build", events_parquet, dbt_db, monkeypatch)

    with (
        duckdb.connect(str(scripts_db)) as scripts,
        duckdb.connect(str(dbt_db)) as dbt,
    ):
        for table in COMPARED_TABLES:
            pd.testing.assert_frame_equal(
                _sorted_frame(scripts, table),
                _sorted_frame(dbt, table),
                check_dtype=False,
                obj=table,
            )


def test_daily_kpi_keeps_gmv_of_days_without_session_starts(
    tmp_path: Path, monkeypatch
) -> None:
    """A session that crosses midnight must not drop the next day's GMV."""
    events = pd.DataFrame(
        [
            ("2020-01-01 23:50", "view", 9.0),
            ("2020-01-01 23:55", "cart", 9.0),
            ("2020-01-02 00:05", "purchase", 9.0),
        ],
        columns=["event_time", "event_type", "price"],
    ).assign(
        event_time=lambda frame: pd.to_datetime(frame["event_time"]),
        product_id=1,
        category_id=1,
        category_code="beauty",
        brand="brand",
        user_id=1,
        user_session="night_session",
    )
    events_parquet = tmp_path / "events.parquet"
    events.to_parquet(events_parquet, index=False)
    dbt_db = tmp_path / "dbt.duckdb"
    _run_dbt("run", events_parquet, dbt_db, monkeypatch)

    with duckdb.connect(str(dbt_db)) as connection:
        daily = connection.sql(
            "SELECT event_date, sessions_cnt, gmv FROM mart_kpi_daily ORDER BY event_date"
        ).fetchall()

    assert [(str(day), sessions, gmv) for day, sessions, gmv in daily] == [
        ("2020-01-01", 1, 0.0),
        ("2020-01-02", 0, 9.0),
    ]
