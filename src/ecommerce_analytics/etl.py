import json
from collections.abc import Sequence
from pathlib import Path

import pandas as pd

from ecommerce_analytics.config import PROCESSED_DATA_DIR, RAW_DATA_DIR
from ecommerce_analytics.data_checks import REQUIRED_EVENT_COLUMNS, find_missing_columns
from ecommerce_analytics.logging_utils import get_logger

logger = get_logger(__name__)
PROCESSED_EVENTS_FILE = PROCESSED_DATA_DIR / "events_clean.parquet"
ETL_AUDIT_FILE = PROCESSED_DATA_DIR / "etl_quality_summary.json"
ALLOWED_EVENT_TYPES = {"view", "cart", "remove_from_cart", "purchase"}


def find_raw_files(raw_data_dir: Path = RAW_DATA_DIR) -> list[Path]:
    return sorted(raw_data_dir.glob("*.csv"))


def load_raw_events(raw_files: Sequence[Path] | None = None) -> pd.DataFrame:
    files = list(raw_files) if raw_files is not None else find_raw_files()

    if not files:
        raise FileNotFoundError(
            "В data/raw/ не найдены CSV-файлы. "
            "Положите сырые файлы Kaggle в data/raw/ и запустите ETL повторно."
        )

    frames = [pd.read_csv(file) for file in files]
    return pd.concat(frames, ignore_index=True)


def clean_events(events: pd.DataFrame) -> pd.DataFrame:
    missing_columns = find_missing_columns(events.columns, REQUIRED_EVENT_COLUMNS)
    if missing_columns:
        ordered_columns = ", ".join(sorted(missing_columns))
        raise ValueError(f"В сырых данных отсутствуют обязательные колонки: {ordered_columns}")

    clean_data = events.copy()
    clean_data["event_time"] = pd.to_datetime(clean_data["event_time"], errors="coerce")
    clean_data["price"] = pd.to_numeric(clean_data["price"], errors="coerce").astype(float)
    clean_data["product_id"] = pd.to_numeric(
        clean_data["product_id"], errors="coerce"
    )
    clean_data["user_id"] = pd.to_numeric(clean_data["user_id"], errors="coerce")
    clean_data["event_type"] = clean_data["event_type"].astype("string").str.strip()
    clean_data = clean_data.drop_duplicates()
    valid_rows = (
        clean_data["event_time"].notna()
        & clean_data["event_type"].isin(ALLOWED_EVENT_TYPES)
        & clean_data["product_id"].notna()
        & clean_data["user_id"].notna()
        & clean_data["price"].notna()
        & (clean_data["price"] >= 0)
    )
    clean_data = clean_data.loc[valid_rows].reset_index(drop=True)
    return clean_data


def save_processed_events(
    events: pd.DataFrame,
    output_path: Path = PROCESSED_EVENTS_FILE,
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    events.to_parquet(output_path, index=False)
    return output_path


def _sql_string(value: Path) -> str:
    return "'" + value.resolve().as_posix().replace("'", "''") + "'"


def _validate_raw_file_columns(raw_files: Sequence[Path]) -> None:
    for file in raw_files:
        columns = pd.read_csv(file, nrows=0).columns
        missing_columns = find_missing_columns(columns, REQUIRED_EVENT_COLUMNS)
        if missing_columns:
            ordered_columns = ", ".join(sorted(missing_columns))
            raise ValueError(
                f"В файле {file.name} отсутствуют обязательные колонки: {ordered_columns}"
            )


def _save_processed_events_with_duckdb(
    raw_files: Sequence[Path],
    output_path: Path,
    audit_path: Path | None = None,
) -> Path:
    import duckdb

    output_path.parent.mkdir(parents=True, exist_ok=True)
    audit_path = audit_path or output_path.with_name("etl_quality_summary.json")
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    files_sql = "[" + ", ".join(_sql_string(file) for file in raw_files) + "]"
    output_sql = _sql_string(output_path)

    with duckdb.connect() as connection:
        connection.execute(
            f"""
            CREATE TEMP VIEW normalized_events AS
            SELECT
                TRY_CAST(event_time AS TIMESTAMP) AS event_time,
                NULLIF(TRIM(CAST(event_type AS VARCHAR)), '') AS event_type,
                TRY_CAST(product_id AS BIGINT) AS product_id,
                TRY_CAST(category_id AS BIGINT) AS category_id,
                NULLIF(TRIM(CAST(category_code AS VARCHAR)), '') AS category_code,
                NULLIF(TRIM(CAST(brand AS VARCHAR)), '') AS brand,
                TRY_CAST(price AS DOUBLE) AS price,
                TRY_CAST(user_id AS BIGINT) AS user_id,
                NULLIF(TRIM(CAST(user_session AS VARCHAR)), '') AS user_session
            FROM read_csv_auto(
                {files_sql},
                union_by_name = true,
                header = true,
                all_varchar = true
            )
            """
        )
        connection.execute(
            """
            CREATE TEMP VIEW valid_events AS
            SELECT *
            FROM normalized_events
            WHERE event_time IS NOT NULL
                AND event_type IN ('view', 'cart', 'remove_from_cart', 'purchase')
                AND product_id IS NOT NULL
                AND user_id IS NOT NULL
                AND price IS NOT NULL
                AND price >= 0
            """
        )
        audit_frame = connection.execute(
            """
            WITH summary AS (
                SELECT
                    COUNT(*) AS raw_rows,
                    COUNT(*) FILTER (WHERE event_time IS NULL) AS invalid_event_time_rows,
                    COUNT(*) FILTER (WHERE price IS NULL) AS invalid_price_rows,
                    COUNT(*) FILTER (WHERE product_id IS NULL) AS missing_product_id_rows,
                    COUNT(*) FILTER (WHERE user_id IS NULL) AS missing_user_id_rows,
                    COUNT(*) FILTER (WHERE user_session IS NULL) AS missing_session_rows,
                    COUNT(*) FILTER (WHERE category_code IS NULL) AS missing_category_code_rows,
                    COUNT(*) FILTER (WHERE brand IS NULL) AS missing_brand_rows,
                    COUNT(*) FILTER (
                        WHERE event_type IS NULL
                            OR event_type NOT IN (
                                'view', 'cart', 'remove_from_cart', 'purchase'
                            )
                    ) AS unexpected_event_type_rows,
                    COUNT(*) FILTER (WHERE price < 0) AS negative_price_rows,
                    COUNT(*) FILTER (WHERE price = 0) AS zero_price_rows,
                    COUNT(*) FILTER (
                        WHERE event_type = 'purchase' AND price < 0
                    ) AS negative_purchase_rows,
                    COALESCE(
                        SUM(price) FILTER (
                            WHERE event_type = 'purchase' AND price < 0
                        ),
                        0
                    ) AS negative_purchase_amount,
                    QUANTILE_CONT(price, 0.99) FILTER (WHERE price > 0) AS price_p99,
                    QUANTILE_CONT(price, 0.999) FILTER (WHERE price > 0) AS price_p999
                FROM normalized_events
            ),
            valid_counts AS (
                SELECT COUNT(*) AS valid_rows_before_dedup
                FROM valid_events
            ),
            clean_counts AS (
                SELECT COUNT(*) AS clean_rows
                FROM (SELECT DISTINCT * FROM valid_events)
            )
            SELECT
                summary.*,
                valid_counts.valid_rows_before_dedup,
                clean_counts.clean_rows,
                valid_counts.valid_rows_before_dedup - clean_counts.clean_rows
                    AS exact_duplicate_rows,
                summary.raw_rows - clean_counts.clean_rows AS excluded_rows_total
            FROM summary, valid_counts, clean_counts
            """
        ).fetchdf()
        audit = {}
        for key, value in audit_frame.iloc[0].to_dict().items():
            normalized_value = value.item() if hasattr(value, "item") else value
            if key.endswith("_rows") or key in {
                "valid_rows_before_dedup",
                "clean_rows",
                "excluded_rows_total",
            }:
                normalized_value = int(normalized_value)
            audit[key] = normalized_value
        audit["raw_files"] = [file.name for file in raw_files]
        audit["price_outlier_definition"] = "price > price_p999; retained for analysis"
        audit_path.write_text(
            json.dumps(audit, ensure_ascii=False, indent=2, default=str) + "\n",
            encoding="utf-8",
        )
        connection.execute(
            f"""
            COPY (SELECT DISTINCT * FROM valid_events)
            TO {output_sql}
            (FORMAT PARQUET, COMPRESSION ZSTD)
            """
        )

    return output_path


def run_etl(
    raw_data_dir: Path = RAW_DATA_DIR,
    output_path: Path = PROCESSED_EVENTS_FILE,
) -> Path:
    raw_files = find_raw_files(raw_data_dir)
    logger.info("Найдено CSV-файлов: %s", len(raw_files))

    if not raw_files:
        load_raw_events(raw_files)

    _validate_raw_file_columns(raw_files)

    saved_path = _save_processed_events_with_duckdb(raw_files, output_path)
    logger.info("ETL-аудит сохранён: %s", output_path.with_name(ETL_AUDIT_FILE.name))
    logger.info("Очищенные события сохранены: %s", saved_path)
    return saved_path
