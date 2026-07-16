from pathlib import Path

import duckdb
import pandas as pd

from ecommerce_analytics.build_marts import EXPORT_TABLES, build_marts


def test_small_fixture_builds_expected_kpis(tmp_path: Path) -> None:
    events_path = tmp_path / "events.parquet"
    database_path = tmp_path / "ecommerce.duckdb"
    marts_dir = tmp_path / "marts"
    columns = {
        "category_id": 1,
        "category_code": "beauty",
        "brand": "brand",
    }
    events = pd.DataFrame(
        [
            {
                **columns,
                "event_time": pd.Timestamp("2020-01-01 10:00"),
                "event_type": "view",
                "product_id": 1,
                "price": 10.0,
                "user_id": 1,
                "user_session": "u1_order_1",
            },
            {
                **columns,
                "event_time": pd.Timestamp("2020-01-01 10:01"),
                "event_type": "cart",
                "product_id": 1,
                "price": 10.0,
                "user_id": 1,
                "user_session": "u1_order_1",
            },
            {
                **columns,
                "event_time": pd.Timestamp("2020-01-01 10:02"),
                "event_type": "purchase",
                "product_id": 1,
                "price": 10.0,
                "user_id": 1,
                "user_session": "u1_order_1",
            },
            {
                **columns,
                "event_time": pd.Timestamp("2020-01-10 10:00"),
                "event_type": "purchase",
                "product_id": 2,
                "price": 20.0,
                "user_id": 1,
                "user_session": "u1_order_2",
            },
            {
                **columns,
                "event_time": pd.Timestamp("2020-01-02 10:00"),
                "event_type": "view",
                "product_id": 3,
                "price": 5.0,
                "user_id": 2,
                "user_session": "u2_browse",
            },
        ]
    )
    events.to_parquet(events_path, index=False)

    build_marts(events_path, database_path, marts_dir=marts_dir)

    with duckdb.connect(str(database_path)) as connection:
        session_kpis = connection.execute(
            """
            SELECT
                COUNT(*) AS sessions_cnt,
                COUNT(*) FILTER (WHERE purchase_flag = 1) AS purchase_sessions_cnt,
                SUM(gmv) AS gmv
            FROM fct_sessions
            """
        ).fetchone()
        repeat = connection.execute(
            """
            SELECT
                SUM(buyers_cnt),
                SUM(repeat_buyers_total_cnt)
            FROM mart_repeat_purchase
            """
        ).fetchone()

    assert session_kpis == (3, 2, 30.0)
    assert repeat == (1, 1)
    for table in EXPORT_TABLES:
        assert (marts_dir / f"{table}.csv").exists()
