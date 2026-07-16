from pathlib import Path

import duckdb
import pandas as pd

from ecommerce_analytics.build_marts import MARTS_DATABASE

FEATURE_COLUMNS = [
    "session_duration_minutes",
    "events_cnt",
    "views_cnt",
    "carts_cnt",
    "distinct_products_cnt",
    "distinct_categories_cnt",
    "avg_price_viewed",
    "hour",
    "day_of_week",
    "is_weekend",
    "user_previous_sessions_cnt",
    "user_previous_purchases_cnt",
]
TARGET_COLUMN = "purchase_flag"


def build_session_features(
    database_path: Path = MARTS_DATABASE,
    limit: int | None = None,
) -> pd.DataFrame:
    if not database_path.exists():
        raise FileNotFoundError(
            "Не найдена база data/marts/ecommerce.duckdb. "
            "Сначала запустите python scripts/build_marts.py."
        )

    limit_sql = f"LIMIT {limit}" if limit is not None else ""
    query = f"""
    WITH session_event_features AS (
        SELECT
            session_key,
            AVG(CASE WHEN event_type = 'view' THEN price ELSE NULL END) AS avg_price_viewed
        FROM stg_sessionized_events
        GROUP BY session_key
    ),
    session_features AS (
        SELECT
            sessions.session_key AS session_id,
            sessions.user_id,
            sessions.session_start,
            sessions.session_duration_minutes,
            sessions.events_cnt,
            sessions.views_cnt,
            sessions.carts_cnt,
            sessions.distinct_products_cnt,
            sessions.distinct_categories_cnt,
            COALESCE(session_event_features.avg_price_viewed, 0) AS avg_price_viewed,
            EXTRACT('hour' FROM sessions.session_start) AS hour,
            EXTRACT('dow' FROM sessions.session_start) AS day_of_week,
            CASE
                WHEN EXTRACT('dow' FROM sessions.session_start) IN (0, 6) THEN 1
                ELSE 0
            END AS is_weekend,
            COALESCE(
                COUNT(*) OVER (
                    PARTITION BY sessions.user_id
                    ORDER BY sessions.session_start, sessions.session_key
                    ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
                ),
                0
            ) AS user_previous_sessions_cnt,
            COALESCE(
                SUM(sessions.purchase_flag) OVER (
                    PARTITION BY sessions.user_id
                    ORDER BY sessions.session_start, sessions.session_key
                    ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
                ),
                0
            ) AS user_previous_purchases_cnt,
            sessions.purchase_flag
        FROM fct_sessions AS sessions
        LEFT JOIN session_event_features
            ON sessions.session_key = session_event_features.session_key
    )
    SELECT *
    FROM session_features
    ORDER BY session_start, session_id
    {limit_sql}
    """

    with duckdb.connect(str(database_path), read_only=True) as connection:
        return connection.execute(query).fetchdf()
