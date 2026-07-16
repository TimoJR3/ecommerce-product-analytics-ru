import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ecommerce_analytics.logging_utils import get_logger
from ecommerce_analytics.reporting import generate_reports

logger = get_logger(__name__)


if __name__ == "__main__":
    snapshot = generate_reports()
    logger.info(
        "KPI snapshot построен: %s событий",
        snapshot["event_level"]["events_cnt"],
    )
