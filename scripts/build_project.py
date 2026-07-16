import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ecommerce_analytics.build_marts import build_marts
from ecommerce_analytics.etl import run_etl
from ecommerce_analytics.logging_utils import get_logger
from ecommerce_analytics.reporting import generate_reports
from ecommerce_analytics.visualizations import generate_visualizations
from scripts.export_for_datalens import export_for_datalens

logger = get_logger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build analytical project artifacts.")
    parser.add_argument(
        "--skip-etl",
        action="store_true",
        help="Skip raw CSV to processed parquet step.",
    )
    parser.add_argument(
        "--skip-bi-export",
        action="store_true",
        help="Skip DataLens CSV export step.",
    )
    args = parser.parse_args()

    if not args.skip_etl:
        logger.info("Запуск ETL")
        run_etl()

    logger.info("Сборка DuckDB marts")
    build_marts()

    logger.info("Генерация KPI snapshot и отчётов качества")
    generate_reports()

    logger.info("Генерация статических визуализаций")
    generate_visualizations()

    if not args.skip_bi_export:
        logger.info("Экспорт CSV для Yandex DataLens")
        export_for_datalens()


if __name__ == "__main__":
    main()
