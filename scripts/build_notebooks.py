from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

PROJECT_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"


def write_notebook(file_name: str, cells: list) -> None:
    notebook = new_notebook(
        cells=cells,
        metadata={
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.11"},
        },
    )
    nbformat.write(notebook, NOTEBOOKS_DIR / file_name)


def build_product_analysis() -> None:
    cells = [
        new_markdown_cell(
            """# E-commerce product analytics

Краткий воспроизводимый анализ агрегатов DuckDB. Grain воронки — аналитическая сессия,
заказ — прокси purchase-сессии. Event-level отношения показаны отдельно и не называются
конверсией продукта."""
        ),
        new_code_cell(
            """import json
from pathlib import Path

import duckdb
import pandas as pd
from IPython.display import Image, display

PROJECT_ROOT = Path.cwd()
DATABASE_PATH = PROJECT_ROOT / "data/marts/ecommerce.duckdb"
SNAPSHOT_PATH = PROJECT_ROOT / "reports/kpi_snapshot.json"
snapshot = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
connection = duckdb.connect(str(DATABASE_PATH), read_only=True)"""
        ),
        new_markdown_cell("## 1. Краткий итог"),
        new_code_cell(
            """summary = pd.DataFrame(
    [
        ("Clean events", snapshot["event_level"]["events_cnt"]),
        ("Analytical sessions", snapshot["session_level"]["analytical_sessions_cnt"]),
        ("Purchase sessions", snapshot["session_level"]["purchase_sessions_cnt"]),
        ("GMV", round(snapshot["gmv"]["gmv"], 2)),
        (
            "Ordered view→purchase",
            snapshot["session_level"]["ordered_funnel"][2]["total_conversion_rate"],
        ),
        (
            "30-day repeat purchase",
            snapshot["repeat_purchase"]["repeat_purchase_rate_30d"],
        ),
        (
            "Weighted M1 retention",
            snapshot["retention"]["weighted_m1_retention_rate_complete_cohorts"],
        ),
    ],
    columns=["metric", "value"],
)
display(summary)"""
        ),
        new_markdown_cell("## 2. Данные и качество"),
        new_code_cell(
            """audit = json.loads(
    (PROJECT_ROOT / "data/processed/etl_quality_summary.json").read_text(encoding="utf-8")
)
quality_summary = pd.DataFrame(
    {
        "check": [
            "raw_rows",
            "clean_rows",
            "exact_duplicate_rows",
            "negative_price_rows",
            "missing_session_rows",
            "missing_category_code_rows",
            "missing_brand_rows",
        ],
        "rows": [
            audit["raw_rows"],
            audit["clean_rows"],
            audit["exact_duplicate_rows"],
            audit["negative_price_rows"],
            audit["missing_session_rows"],
            audit["missing_category_code_rows"],
            audit["missing_brand_rows"],
        ],
    }
)
display(quality_summary)"""
        ),
        new_markdown_cell("## 3. KPI и ordered funnel"),
        new_code_cell(
            """funnel = connection.execute(
    '''
    SELECT
        step_order,
        step,
        SUM(sessions_cnt)::BIGINT AS sessions_cnt,
        SUM(sessions_cnt)::DOUBLE / NULLIF(SUM(first_step_sessions_cnt), 0)
            AS total_conversion_rate
    FROM mart_ordered_funnel_daily
    GROUP BY step_order, step
    ORDER BY step_order
    '''
).fetchdf()
display(funnel)
display(Image(filename=str(PROJECT_ROOT / "reports/figures/ordered_session_funnel.png")))"""
        ),
        new_markdown_cell("## 4. Динамика GMV и session conversion"),
        new_code_cell(
            """weekly = connection.execute(
    '''
    SELECT
        DATE_TRUNC('week', event_date)::DATE AS week,
        SUM(gmv) AS gmv,
        SUM(purchase_sessions_cnt)::DOUBLE / NULLIF(SUM(sessions_cnt), 0)
            AS session_purchase_rate
    FROM mart_kpi_daily
    GROUP BY week
    ORDER BY week
    '''
).fetchdf()
display(weekly.tail(10))
display(Image(filename=str(PROJECT_ROOT / "reports/figures/weekly_gmv.png")))
display(Image(filename=str(PROJECT_ROOT / "reports/figures/weekly_session_conversion.png")))"""
        ),
        new_markdown_cell("## 5. Cohort retention"),
        new_code_cell(
            """retention = connection.execute(
    '''
    SELECT cohort_month, months_since_first_purchase, active_users, cohort_size,
           retention_rate, complete_calendar_month_flag
    FROM mart_retention
    ORDER BY cohort_month, months_since_first_purchase
    '''
).fetchdf()
display(retention)
display(Image(filename=str(PROJECT_ROOT / "reports/figures/cohort_retention.png")))"""
        ),
        new_markdown_cell("## 6. Repeat purchase и сегменты"),
        new_code_cell(
            """repeat_purchase = connection.execute(
    "SELECT * FROM mart_repeat_purchase ORDER BY cohort_month"
).fetchdf()
segments = connection.execute(
    "SELECT * FROM mart_user_segment_summary ORDER BY users_cnt DESC"
).fetchdf()
display(repeat_purchase)
display(segments)
display(Image(filename=str(PROJECT_ROOT / "reports/figures/user_segments.png")))"""
        ),
        new_markdown_cell(
            """## 7. Выводы

- Самая большая абсолютная потеря — view→cart: теряется 3 556 046 сессий.
- Самый высокий относительный drop-off — cart→purchase (86,08%).
- Ordered cart→purchase равна 13,92%; ранние out-of-order события не ломают позднюю
  валидную последовательность.
- 13,32% и 22,75% — отношения числа purchase-событий к view/cart-событиям, а не
  session conversion.
- Repeat purchase по отдельным purchase-сессиям равен 21,09% за всё окно и 13,71%
  за 30 дней среди пользователей с полным окном.
- Когортные результаты описывают только пятимесячное наблюдение и подвержены
  left/right censoring."""
        ),
        new_code_cell("connection.close()"),
    ]
    write_notebook("01_product_analysis.ipynb", cells)


def build_data_quality() -> None:
    cells = [
        new_markdown_cell(
            """# Воспроизводимый data-quality audit

Проверки разделены на raw→clean reconciliation и диагностические проверки
clean/session-слоёв. Положительные ценовые выбросы отмечаются, но не удаляются
без справочника товаров."""
        ),
        new_code_cell(
            """import json
from pathlib import Path

import duckdb
import pandas as pd
from IPython.display import display

PROJECT_ROOT = Path.cwd()
audit = json.loads(
    (PROJECT_ROOT / "data/processed/etl_quality_summary.json").read_text(encoding="utf-8")
)
display(pd.DataFrame([audit]).T.rename(columns={0: "value"}))"""
        ),
        new_code_cell(
            """quality_sql = (
    PROJECT_ROOT / "sql/quality/01_anomaly_checks.sql"
).read_text(encoding="utf-8")
with duckdb.connect(
    str(PROJECT_ROOT / "data/marts/ecommerce.duckdb"),
    read_only=True,
) as connection:
    clean_checks = connection.execute(quality_sql).fetchdf()
display(clean_checks)"""
        ),
        new_markdown_cell(
            """## Интерпретация

- После очистки нет пропусков обязательных ключей, неожиданных event types,
  отрицательных цен и точных дублей.
- Нулевые и p99,9+ цены остаются диагностикой, а не автоматически ошибочными строками.
- Неполные category/brand ограничивают срезы по ассортименту.
- Длинные source-сессии и ранний нарушенный порядок этапов отражают свойства
  источника; ordered funnel отдельно ищет корректную последовательность."""
        ),
    ]
    write_notebook("03_data_quality.ipynb", cells)


def build_propensity_model() -> None:
    cells = [
        new_markdown_cell(
            """# Необязательное приложение: purchase propensity

Модель не является основным результатом проекта. Для воспроизводимого примера
используется ограниченная выборка, time split и только test-period deciles.
`D1` всегда означает максимальный score."""
        ),
        new_code_cell(
            """import sys
from pathlib import Path

PROJECT_ROOT = Path.cwd()
sys.path.insert(0, str(PROJECT_ROOT / "src"))
sys.path.insert(0, str(PROJECT_ROOT))

from ecommerce_analytics.features import FEATURE_COLUMNS, build_session_features
from ecommerce_analytics.modeling import (
    evaluate_model,
    make_time_split,
    train_baseline_model,
    train_tree_model,
)
from scripts.export_for_datalens import assign_score_deciles

features = build_session_features(limit=100_000)
train_data, test_data = make_time_split(features)
baseline = train_baseline_model(train_data)
tree = train_tree_model(train_data)
metrics = {
    "baseline": evaluate_model(baseline, test_data),
    "tree": evaluate_model(tree, test_data),
}
metrics"""
        ),
        new_code_cell(
            """test_scores = test_data[["purchase_flag"]].copy()
test_scores["score"] = tree.predict_proba(test_data[FEATURE_COLUMNS])[:, 1]
test_scores["score_decile"] = assign_score_deciles(test_scores["score"])
deciles = (
    test_scores.groupby("score_decile")
    .agg(
        sessions_cnt=("purchase_flag", "size"),
        purchases_cnt=("purchase_flag", "sum"),
        purchase_rate=("purchase_flag", "mean"),
        avg_score=("score", "mean"),
    )
    .reset_index()
    .sort_values("score_decile")
)
deciles"""
        ),
        new_markdown_cell(
            """Метрики на этой ограниченной выборке не переносятся в бизнес-выводы.
Production-оценка требует зафиксированного observation window, калибровки,
drift monitoring и онлайн-эксперимента."""
        ),
    ]
    write_notebook("02_propensity_model.ipynb", cells)


if __name__ == "__main__":
    NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)
    build_product_analysis()
    build_data_quality()
    build_propensity_model()
