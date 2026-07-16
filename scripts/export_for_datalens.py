import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import duckdb
import pandas as pd

from ecommerce_analytics.config import MARTS_DATA_DIR
from ecommerce_analytics.logging_utils import get_logger

logger = get_logger(__name__)

DATABASE_PATH = MARTS_DATA_DIR / "ecommerce.duckdb"
PROPENSITY_SCORES_PATH = MARTS_DATA_DIR / "propensity_scores.parquet"
PROPENSITY_SCORES_CSV_PATH = MARTS_DATA_DIR / "propensity_scores.csv"
DATALENS_PROPENSITY_SCORES_PATH = MARTS_DATA_DIR / "datalens_propensity_scores.csv"
DATALENS_PROPENSITY_DECILES_PATH = MARTS_DATA_DIR / "datalens_propensity_deciles.csv"
MAX_SESSION_LEVEL_EXPORT_BYTES = 200 * 1024 * 1024
SCORE_COLUMNS = [
    "score",
    "propensity_score",
    "prediction_score",
    "purchase_probability",
    "model_score",
]
TARGET_COLUMNS = [
    "purchase_flag",
    "target",
    "actual_purchase",
]


def export_frame(data: pd.DataFrame, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(output_path, index=False, encoding="utf-8")
    logger.info("CSV сохранен: %s", output_path)


def read_table_or_file(
    connection: duckdb.DuckDBPyConnection | None,
    table_name: str,
) -> pd.DataFrame | None:
    if connection is not None:
        try:
            return connection.execute(f"SELECT * FROM {table_name}").fetchdf()
        except duckdb.CatalogException:
            logger.warning("В DuckDB нет таблицы: %s", table_name)

    parquet_path = MARTS_DATA_DIR / f"{table_name}.parquet"
    csv_path = MARTS_DATA_DIR / f"{table_name}.csv"

    if parquet_path.exists():
        return pd.read_parquet(parquet_path)
    if csv_path.exists():
        return pd.read_csv(csv_path)

    logger.warning("Не найдена витрина для экспорта: %s", table_name)
    return None


def export_sessions_summary(connection: duckdb.DuckDBPyConnection) -> None:
    query = """
    WITH sessions AS (
        SELECT
            CAST(session_start AS DATE) AS session_date,
            CASE
                WHEN events_cnt = 1 THEN '01 событие'
                WHEN events_cnt BETWEEN 2 AND 3 THEN '02-03 события'
                WHEN events_cnt BETWEEN 4 AND 7 THEN '04-07 событий'
                WHEN events_cnt BETWEEN 8 AND 15 THEN '08-15 событий'
                ELSE '16+ событий'
            END AS session_depth_segment,
            COUNT(*) AS sessions_cnt,
            SUM(purchase_flag) AS purchase_sessions_cnt,
            SUM(CASE WHEN carts_cnt > 0 THEN 1 ELSE 0 END) AS cart_sessions_cnt,
            SUM(CASE WHEN carts_cnt > 0 AND purchases_cnt = 0 THEN 1 ELSE 0 END)
                AS abandoned_cart_sessions_cnt,
            SUM(gmv) AS gmv,
            AVG(session_duration_minutes) AS avg_session_duration_minutes,
            AVG(events_cnt) AS avg_events_cnt
        FROM fct_sessions
        GROUP BY
            session_date,
            session_depth_segment
    )
    SELECT
        session_date,
        session_depth_segment,
        sessions_cnt,
        purchase_sessions_cnt,
        cart_sessions_cnt,
        abandoned_cart_sessions_cnt,
        gmv,
        avg_session_duration_minutes,
        avg_events_cnt
    FROM sessions
    ORDER BY
        session_date,
        session_depth_segment
    """
    data = connection.execute(query).fetchdf()
    export_frame(data, MARTS_DATA_DIR / "datalens_sessions_summary.csv")


def find_first_column(data: pd.DataFrame, candidates: list[str]) -> str | None:
    for column in candidates:
        if column in data.columns:
            return column
    return None


def assign_score_deciles(scores: pd.Series) -> pd.Series:
    if scores.empty:
        return pd.Series(dtype="int64", index=scores.index)

    ranks = scores.rank(method="first", ascending=False)
    rows_cnt = len(scores)
    if rows_cnt == 1:
        return pd.Series(1, index=scores.index, dtype="int64")

    return (1 + ((ranks - 1) * 10 / rows_cnt).astype(int)).clip(1, 10)


def read_propensity_scores() -> pd.DataFrame | None:
    if PROPENSITY_SCORES_PATH.exists():
        return pd.read_parquet(PROPENSITY_SCORES_PATH)
    if PROPENSITY_SCORES_CSV_PATH.exists():
        return pd.read_csv(PROPENSITY_SCORES_CSV_PATH)
    return None


def remove_large_session_level_propensity_export() -> None:
    if (
        DATALENS_PROPENSITY_SCORES_PATH.exists()
        and DATALENS_PROPENSITY_SCORES_PATH.stat().st_size
        > MAX_SESSION_LEVEL_EXPORT_BYTES
    ):
        DATALENS_PROPENSITY_SCORES_PATH.unlink()
        logger.info(
            "Удален слишком большой session-level CSV: %s",
            DATALENS_PROPENSITY_SCORES_PATH,
        )


def export_propensity_deciles() -> None:
    remove_large_session_level_propensity_export()

    data = read_propensity_scores()
    if data is None:
        logger.warning(
            "Файл propensity_scores.parquet или propensity_scores.csv не найден. "
            "Экспорт datalens_propensity_deciles.csv пропущен."
        )
        return

    score_column = find_first_column(data, SCORE_COLUMNS)
    target_column = find_first_column(data, TARGET_COLUMNS)

    if score_column is None:
        logger.warning(
            "В файле скорингов нет колонки score, propensity_score, "
            "prediction_score или purchase_probability. "
            "Экспорт datalens_propensity_deciles.csv пропущен."
        )
        return

    if target_column is None:
        logger.warning(
            "В файле скорингов нет колонки purchase_flag, target или actual_purchase. "
            "Экспорт datalens_propensity_deciles.csv пропущен."
        )
        return

    data = data.copy()
    if "evaluation_split" in data.columns:
        data = data.loc[data["evaluation_split"] == "test"].copy()
    data["score_decile"] = assign_score_deciles(data[score_column])

    aggregations = {
        target_column: ["count", "sum", "mean"],
        score_column: "mean",
    }
    if "gmv" in data.columns:
        aggregations["gmv"] = ["sum", "mean"]

    deciles = data.groupby("score_decile", observed=True).agg(aggregations)
    deciles.columns = [
        "_".join(column_part for column_part in column if column_part)
        for column in deciles.columns.to_flat_index()
    ]
    deciles = deciles.reset_index()
    deciles = deciles.rename(
        columns={
            f"{target_column}_count": "sessions_cnt",
            f"{target_column}_sum": "purchases_cnt",
            f"{target_column}_mean": "purchase_rate",
            f"{score_column}_mean": "avg_score",
            "gmv_sum": "gmv",
            "gmv_mean": "gmv_per_session",
        }
    )
    deciles["score_decile"] = deciles["score_decile"].astype(int)
    deciles = deciles.sort_values("score_decile")

    export_columns = [
        "score_decile",
        "sessions_cnt",
        "purchases_cnt",
        "purchase_rate",
        "avg_score",
        "gmv",
        "gmv_per_session",
    ]
    existing_columns = [column for column in export_columns if column in deciles.columns]
    export_frame(deciles[existing_columns], DATALENS_PROPENSITY_DECILES_PATH)


def export_for_datalens() -> None:
    connection = None
    if DATABASE_PATH.exists():
        connection = duckdb.connect(str(DATABASE_PATH), read_only=True)
    else:
        logger.warning(
            "База data/marts/ecommerce.duckdb не найдена. "
            "Скрипт попробует использовать parquet или CSV из data/marts/."
        )

    try:
        exports = {
            "mart_funnel_daily": "datalens_funnel_daily.csv",
            "mart_retention": "datalens_retention.csv",
            "mart_product_conversion": "datalens_product_conversion.csv",
            "mart_kpi_daily": "datalens_kpi_daily.csv",
            "mart_ordered_funnel_daily": "datalens_ordered_funnel_daily.csv",
            "mart_repeat_purchase": "datalens_repeat_purchase.csv",
            "mart_user_segment_summary": "datalens_user_segments.csv",
            "mart_ordered_product_funnel": "datalens_ordered_product_funnel.csv",
        }

        exported_any = False
        for table_name, file_name in exports.items():
            data = read_table_or_file(connection, table_name)
            if data is None:
                continue
            export_frame(data, MARTS_DATA_DIR / file_name)
            exported_any = True

        if connection is not None:
            export_sessions_summary(connection)
            exported_any = True
        else:
            logger.warning(
                "Сводка сессий требует таблицу fct_sessions в DuckDB. "
                "Экспорт datalens_sessions_summary.csv пропущен."
            )

        export_propensity_deciles()

        if not exported_any:
            raise FileNotFoundError(
                "Не найдены витрины для DataLens. "
                "Сначала запустите python scripts/run_etl.py и python scripts/build_marts.py."
            )
    finally:
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    export_for_datalens()
