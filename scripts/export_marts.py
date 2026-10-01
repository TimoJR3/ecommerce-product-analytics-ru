"""Export marts built by dbt from DuckDB to parquet/CSV for BI and reports."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import duckdb

from ecommerce_analytics.build_marts import MARTS_DATABASE, export_marts
from ecommerce_analytics.config import MARTS_DATA_DIR

if __name__ == "__main__":
    with duckdb.connect(str(MARTS_DATABASE), read_only=True) as connection:
        export_marts(connection, MARTS_DATA_DIR)
