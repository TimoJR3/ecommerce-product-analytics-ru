from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

from ecommerce_analytics.build_marts import MARTS_DATABASE, SQL_DIR
from ecommerce_analytics.config import PROCESSED_DATA_DIR, REPORTS_DIR

KPI_SNAPSHOT_PATH = REPORTS_DIR / "kpi_snapshot.json"
DATA_QUALITY_REPORT_PATH = REPORTS_DIR / "data_quality_report.md"
BUSINESS_SUMMARY_PATH = REPORTS_DIR / "final_business_summary.md"
ETL_AUDIT_PATH = PROCESSED_DATA_DIR / "etl_quality_summary.json"


def _scalar(connection: duckdb.DuckDBPyConnection, query: str) -> Any:
    return connection.execute(query).fetchone()[0]


def _records(frame: pd.DataFrame) -> list[dict[str, Any]]:
    return json.loads(frame.to_json(orient="records", date_format="iso"))


def _percentage(value: float) -> str:
    return f"{value * 100:.2f}%".replace(".", ",")


def _number(value: float | int, decimals: int = 0) -> str:
    return f"{value:,.{decimals}f}".replace(",", " ").replace(".", ",")


def build_kpi_snapshot(
    database_path: Path = MARTS_DATABASE,
    output_path: Path = KPI_SNAPSHOT_PATH,
) -> dict[str, Any]:
    if not database_path.exists():
        raise FileNotFoundError(f"DuckDB database not found: {database_path}")

    with duckdb.connect(str(database_path), read_only=True) as connection:
        base = connection.execute(
            """
            SELECT
                MIN(event_time) AS observation_start,
                MAX(event_time) AS observation_end,
                COUNT(*) AS events_cnt,
                COUNT(DISTINCT user_id) AS users_cnt,
                COUNT(DISTINCT NULLIF(TRIM(CAST(user_session AS VARCHAR)), ''))
                    AS source_session_ids_cnt,
                COUNT(*) FILTER (WHERE event_type = 'view') AS view_events_cnt,
                COUNT(*) FILTER (WHERE event_type = 'cart') AS cart_events_cnt,
                COUNT(*) FILTER (WHERE event_type = 'purchase') AS purchase_events_cnt,
                SUM(
                    CASE
                        WHEN event_type = 'purchase' AND price > 0 THEN price
                        ELSE 0
                    END
                ) AS gmv
            FROM fct_events
            """
        ).fetchdf().iloc[0]
        sessions = connection.execute(
            """
            SELECT
                COUNT(*) AS analytical_sessions_cnt,
                COUNT(*) FILTER (WHERE session_origin = 'source') AS source_sessions_cnt,
                COUNT(*) FILTER (
                    WHERE session_origin = 'derived_timeout'
                ) AS derived_sessions_cnt,
                COUNT(*) FILTER (WHERE purchase_flag = 1) AS purchase_sessions_cnt
            FROM fct_sessions
            """
        ).fetchdf().iloc[0]
        funnel = connection.execute(
            """
            SELECT
                step_order,
                step,
                SUM(sessions_cnt)::BIGINT AS sessions_cnt,
                SUM(previous_step_sessions_cnt)::BIGINT
                    AS previous_step_sessions_cnt,
                SUM(first_step_sessions_cnt)::BIGINT AS first_step_sessions_cnt,
                SUM(sessions_cnt)::DOUBLE
                    / NULLIF(SUM(previous_step_sessions_cnt), 0)
                    AS step_conversion_rate,
                SUM(sessions_cnt)::DOUBLE
                    / NULLIF(SUM(first_step_sessions_cnt), 0)
                    AS total_conversion_rate,
                1 - SUM(sessions_cnt)::DOUBLE
                    / NULLIF(SUM(previous_step_sessions_cnt), 0)
                    AS drop_off_rate
            FROM mart_ordered_funnel_daily
            GROUP BY step_order, step
            ORDER BY step_order
            """
        ).fetchdf()
        repeat = connection.execute(
            """
            SELECT
                SUM(buyers_cnt)::BIGINT AS buyers_cnt,
                SUM(repeat_buyers_total_cnt)::BIGINT AS repeat_buyers_total_cnt,
                SUM(repeat_buyers_total_cnt)::DOUBLE
                    / NULLIF(SUM(buyers_cnt), 0)
                    AS repeat_purchase_rate_observed,
                SUM(eligible_30d_buyers_cnt)::BIGINT AS eligible_30d_buyers_cnt,
                SUM(repeat_buyers_30d_cnt)::BIGINT AS repeat_buyers_30d_cnt,
                SUM(repeat_buyers_30d_cnt)::DOUBLE
                    / NULLIF(SUM(eligible_30d_buyers_cnt), 0)
                    AS repeat_purchase_rate_30d
            FROM mart_repeat_purchase
            """
        ).fetchdf().iloc[0]
        retention_m1 = connection.execute(
            """
            SELECT
                SUM(active_users)::BIGINT AS active_users_cnt,
                SUM(cohort_size)::BIGINT AS cohort_users_cnt,
                SUM(active_users)::DOUBLE / NULLIF(SUM(cohort_size), 0)
                    AS weighted_retention_rate
            FROM mart_retention
            WHERE months_since_first_purchase = 1
                AND complete_calendar_month_flag = 1
            """
        ).fetchdf().iloc[0]
        segments = connection.execute(
            """
            SELECT *
            FROM mart_user_segment_summary
            ORDER BY users_cnt DESC
            """
        ).fetchdf()

    event_purchase_to_view = float(base["purchase_events_cnt"] / base["view_events_cnt"])
    event_purchase_to_cart = float(base["purchase_events_cnt"] / base["cart_events_cnt"])
    purchase_sessions = int(sessions["purchase_sessions_cnt"])
    analytical_sessions = int(sessions["analytical_sessions_cnt"])
    gmv = round(float(base["gmv"]), 2)

    snapshot = {
        "metadata": {
            "source": "Kaggle: eCommerce Events History in Cosmetics Shop",
            "observation_start": str(base["observation_start"]),
            "observation_end": str(base["observation_end"]),
            "metric_version": "2.0-session-funnel",
        },
        "event_level": {
            "events_cnt": int(base["events_cnt"]),
            "users_cnt": int(base["users_cnt"]),
            "source_session_ids_cnt": int(base["source_session_ids_cnt"]),
            "view_events_cnt": int(base["view_events_cnt"]),
            "cart_events_cnt": int(base["cart_events_cnt"]),
            "purchase_events_cnt": int(base["purchase_events_cnt"]),
            "event_purchase_to_view_ratio": event_purchase_to_view,
            "event_purchase_to_cart_ratio": event_purchase_to_cart,
        },
        "session_level": {
            "analytical_sessions_cnt": analytical_sessions,
            "source_sessions_cnt": int(sessions["source_sessions_cnt"]),
            "derived_sessions_cnt": int(sessions["derived_sessions_cnt"]),
            "purchase_sessions_cnt": purchase_sessions,
            "all_session_purchase_rate": purchase_sessions / analytical_sessions,
            "ordered_funnel": _records(funnel),
        },
        "gmv": {
            "gmv": gmv,
            "purchase_session_order_proxy_cnt": purchase_sessions,
            "avg_purchase_session_value": round(gmv / purchase_sessions, 6),
        },
        "repeat_purchase": {
            key: (
                int(value)
                if key.endswith("_cnt")
                else float(value)
            )
            for key, value in repeat.to_dict().items()
        },
        "retention": {
            "m1_active_users_cnt": int(retention_m1["active_users_cnt"]),
            "m1_cohort_users_cnt": int(retention_m1["cohort_users_cnt"]),
            "weighted_m1_retention_rate_complete_cohorts": float(
                retention_m1["weighted_retention_rate"]
            ),
        },
        "user_segments": _records(segments),
        "legacy_reconciliation": [
            {
                "metric": "clean events",
                "old_value": 19_583_618,
                "new_value": int(base["events_cnt"]),
                "status": "confirmed",
            },
            {
                "metric": "distinct source user_session",
                "old_value": 4_535_940,
                "new_value": int(base["source_session_ids_cnt"]),
                "status": "confirmed",
            },
            {
                "metric": "analytical sessions",
                "old_value": 4_537_808,
                "new_value": analytical_sessions,
                "status": "corrected_sessionization",
            },
            {
                "metric": "13.32%",
                "old_value": 0.13316881,
                "new_value": event_purchase_to_view,
                "status": "confirmed_but_renamed_event_ratio",
            },
            {
                "metric": "22.75%",
                "old_value": 0.22748718,
                "new_value": event_purchase_to_cart,
                "status": "confirmed_but_renamed_event_ratio",
            },
            {
                "metric": "GMV",
                "old_value": 6_348_267.70,
                "new_value": gmv,
                "status": "confirmed_positive_purchase_prices",
            },
        ],
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return snapshot


def build_data_quality_report(
    database_path: Path = MARTS_DATABASE,
    etl_audit_path: Path = ETL_AUDIT_PATH,
    output_path: Path = DATA_QUALITY_REPORT_PATH,
) -> Path:
    audit = json.loads(etl_audit_path.read_text(encoding="utf-8"))
    quality_sql = (SQL_DIR / "quality/01_anomaly_checks.sql").read_text(encoding="utf-8")
    with duckdb.connect(str(database_path), read_only=True) as connection:
        checks = connection.execute(quality_sql).fetchdf()

    lines = [
        "# Отчёт о качестве данных",
        "",
        "Отчёт генерируется командой `python scripts/generate_reports.py`.",
        "",
        "## Raw → clean",
        "",
        "| Проверка | Строк |",
        "|---|---:|",
        f"| Raw-строки | {_number(audit['raw_rows'])} |",
        f"| Валидные до дедупликации | {_number(audit['valid_rows_before_dedup'])} |",
        f"| Точные дубли | {_number(audit['exact_duplicate_rows'])} |",
        f"| Отрицательная цена | {_number(audit['negative_price_rows'])} |",
        f"| Clean-строки | {_number(audit['clean_rows'])} |",
        f"| Отсутствует исходный user_session | {_number(audit['missing_session_rows'])} |",
        f"| Отсутствует category_code | {_number(audit['missing_category_code_rows'])} |",
        f"| Отсутствует brand | {_number(audit['missing_brand_rows'])} |",
        "",
        (
            f"Отрицательные purchase-события: {_number(audit['negative_purchase_rows'])}; "
            f"сумма цен {_number(audit['negative_purchase_amount'], 2)}. "
            "Они исключены из clean-слоя и показаны отдельно."
        ),
        (
            f"Порог ценового выброса p99,9 = {_number(audit['price_p999'], 2)}. "
            "Положительные выбросы сохранены: без справочника товаров нельзя считать их ошибками."
        ),
        "",
        "## Проверки clean- и session-слоёв",
        "",
        "| Проверка | Строк / объектов | Интерпретация |",
        "|---|---:|---|",
    ]
    benign = {
        "zero_price": "Допустимо для отдельных служебных/бесплатных позиций; не входит в GMV.",
        "price_above_p999": "Аномалия для мониторинга, но не автоматическое исключение.",
        "missing_category_code": "Ограничивает анализ по категориям.",
        "missing_brand": "Ограничивает анализ по брендам.",
        "purchase_without_source_session": "Сессия восстанавливается по таймауту.",
        "sessions_longer_than_24h": "Качество исходного session id; требует бизнес-валидации.",
        "earliest_steps_out_of_order": "Диагностика; ordered funnel ищет позднюю валидную цепочку.",
    }
    for row in checks.itertuples(index=False):
        interpretation = benign.get(
            row.check_name,
            "Ожидается 0 после очистки и построения ключей.",
        )
        lines.append(
            f"| `{row.check_name}` | {_number(row.bad_rows_cnt)} | {interpretation} |"
        )
    lines.extend(
        [
            "",
            "## Решение",
            "",
            "Данные пригодны для event- и session-level анализа с оговорками:",
            "",
            "- `category_code` и `brand` систематически неполны, поэтому товарные срезы смещены;",
            "- покупка представлена событием, а заказ — прокси purchase-сессии;",
            "- в данных нет возвратов, скидок, количества товара и стабильного `order_id`;",
            "- когортные показатели ограничены пятимесячным окном наблюдения.",
            "",
        ]
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def build_business_summary(
    snapshot: dict[str, Any],
    output_path: Path = BUSINESS_SUMMARY_PATH,
) -> Path:
    funnel = {row["step"]: row for row in snapshot["session_level"]["ordered_funnel"]}
    repeat = snapshot["repeat_purchase"]
    retention = snapshot["retention"]
    segments = {row["user_segment"]: row for row in snapshot["user_segments"]}
    lines = [
        "# Бизнес-резюме",
        "",
        "## Подтверждённые результаты",
        "",
        (
            f"- {_number(snapshot['event_level']['events_cnt'])} clean-событий и "
            f"{_number(snapshot['session_level']['analytical_sessions_cnt'])} "
            "аналитических сессий."
        ),
        (
            f"- GMV: {_number(snapshot['gmv']['gmv'], 2)}; "
            f"purchase-сессий: {_number(snapshot['gmv']['purchase_session_order_proxy_cnt'])}; "
            "это прокси заказов, а не истинный order count."
        ),
        (
            f"- Ordered funnel: {_number(funnel['view']['sessions_cnt'])} view-сессий → "
            f"{_number(funnel['cart']['sessions_cnt'])} cart-сессий → "
            f"{_number(funnel['purchase']['sessions_cnt'])} purchase-сессий; "
            f"view→purchase = {_percentage(funnel['purchase']['total_conversion_rate'])}."
        ),
        (
            f"- Repeat purchase по отдельным purchase-сессиям: "
            f"{_percentage(repeat['repeat_purchase_rate_observed'])} за всё окно и "
            f"{_percentage(repeat['repeat_purchase_rate_30d'])} за 30 дней "
            f"для {_number(repeat['eligible_30d_buyers_cnt'])} пользователей с полным окном."
        ),
        (
            f"- Взвешенный M1 retention полных когорт: "
            f"{_percentage(retention['weighted_m1_retention_rate_complete_cohorts'])}."
        ),
        "",
        "## Проверяемые продуктовые гипотезы",
        "",
        (
            "1. Упростить возврат в корзину и checkout для сегмента "
            f"`cart_without_purchase` ({_number(segments['cart_without_purchase']['users_cnt'])} "
            "пользователей). Primary metric: ordered cart→purchase; guardrails: "
            "ошибки оплаты, отмены и возвраты (нужны дополнительные данные)."
        ),
        (
            "2. Улучшить карточки и релевантность рекомендаций для сегмента "
            f"`view_without_cart` ({_number(segments['view_without_cart']['users_cnt'])}). "
            "Primary metric: same-product view→cart; guardrails: GMV на сессию и доля "
            "нулевых цен."
        ),
        (
            "3. Запустить персональное напоминание о повторной покупке после первой "
            "purchase-сессии. Primary metric: 30-day repeat purchase rate; guardrails: "
            "отписки и частота коммуникаций."
        ),
        (
            "4. Разобрать товары с высоким трафиком и низкой same-product conversion "
            "по scatter-графику. Primary metric: purchase-after-cart sessions; guardrails: "
            "GMV и ассортиментная доступность."
        ),
        (
            "5. Добавить в трекинг стабильный `order_id`, quantity, скидку и статус "
            "возврата. Primary metric: доля покупок с полным order context; это повысит "
            "достоверность AOV, repeat purchase и net revenue."
        ),
        "",
        "Uplift намеренно не указан: для него нужен эксперимент или квазиэксперимент.",
        "",
    ]
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def generate_reports(
    database_path: Path = MARTS_DATABASE,
) -> dict[str, Any]:
    snapshot = build_kpi_snapshot(database_path)
    build_data_quality_report(database_path)
    build_business_summary(snapshot)
    return snapshot
