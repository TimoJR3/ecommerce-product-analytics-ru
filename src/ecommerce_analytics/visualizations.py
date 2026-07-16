from __future__ import annotations

from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ecommerce_analytics.build_marts import MARTS_DATABASE
from ecommerce_analytics.config import VISUALS_DIR

plt.switch_backend("Agg")

COLORS = ["#355C7D", "#F67280", "#6C5B7B", "#2A9D8F", "#E9C46A"]


def _save(fig: plt.Figure, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def _style_axis(axis: plt.Axes) -> None:
    axis.spines[["top", "right"]].set_visible(False)
    axis.grid(axis="y", alpha=0.2)


def generate_visualizations(
    database_path: Path = MARTS_DATABASE,
    output_dir: Path = VISUALS_DIR,
) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(database_path), read_only=True) as connection:
        funnel = connection.execute(
            """
            SELECT
                step_order,
                step,
                SUM(sessions_cnt)::BIGINT AS sessions_cnt
            FROM mart_ordered_funnel_daily
            GROUP BY step_order, step
            ORDER BY step_order
            """
        ).fetchdf()
        daily = connection.execute(
            """
            SELECT
                event_date,
                sessions_cnt,
                purchase_sessions_cnt,
                gmv
            FROM mart_kpi_daily
            ORDER BY event_date
            """
        ).fetchdf()
        retention = connection.execute(
            """
            SELECT
                cohort_month,
                months_since_first_purchase,
                retention_rate
            FROM mart_retention
            ORDER BY cohort_month, months_since_first_purchase
            """
        ).fetchdf()
        segments = connection.execute(
            """
            SELECT user_segment, users_cnt
            FROM mart_user_segment_summary
            ORDER BY users_cnt DESC
            """
        ).fetchdf()
        products = connection.execute(
            """
            WITH threshold AS (
                SELECT QUANTILE_CONT(view_sessions_cnt, 0.75) AS views_p75
                FROM mart_ordered_product_funnel
                WHERE view_sessions_cnt > 0
            )
            SELECT
                product_id,
                view_sessions_cnt,
                same_product_purchase_rate
            FROM mart_ordered_product_funnel, threshold
            WHERE view_sessions_cnt >= threshold.views_p75
                AND same_product_purchase_rate IS NOT NULL
            ORDER BY view_sessions_cnt DESC
            LIMIT 1500
            """
        ).fetchdf()

    outputs: list[Path] = []

    fig, axis = plt.subplots(figsize=(8.5, 4.8))
    bars = axis.bar(
        ["Просмотр", "Корзина", "Покупка"],
        funnel["sessions_cnt"],
        color=COLORS[:3],
    )
    first = float(funnel["sessions_cnt"].iloc[0])
    for bar, value in zip(bars, funnel["sessions_cnt"], strict=True):
        axis.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{int(value):,}\n({value / first:.1%})".replace(",", " "),
            ha="center",
            va="bottom",
        )
    axis.set_title("Ordered session funnel")
    axis.set_ylabel("Сессии")
    axis.ticklabel_format(style="plain", axis="y")
    _style_axis(axis)
    outputs.append(_save(fig, output_dir / "ordered_session_funnel.png"))

    daily["event_date"] = pd.to_datetime(daily["event_date"])
    weekly = (
        daily.set_index("event_date")
        .resample("W-MON")
        .agg(
            gmv=("gmv", "sum"),
            sessions_cnt=("sessions_cnt", "sum"),
            purchase_sessions_cnt=("purchase_sessions_cnt", "sum"),
        )
        .reset_index()
    )
    weekly["session_purchase_rate"] = (
        weekly["purchase_sessions_cnt"] / weekly["sessions_cnt"]
    )

    fig, axis = plt.subplots(figsize=(10, 4.8))
    axis.plot(weekly["event_date"], weekly["gmv"], color=COLORS[0], linewidth=2)
    axis.set_title("Недельная динамика GMV")
    axis.set_xlabel("")
    axis.set_ylabel("GMV")
    _style_axis(axis)
    outputs.append(_save(fig, output_dir / "weekly_gmv.png"))

    fig, axis = plt.subplots(figsize=(10, 4.8))
    axis.plot(
        weekly["event_date"],
        weekly["session_purchase_rate"] * 100,
        color=COLORS[1],
        linewidth=2,
    )
    axis.set_title("Недельная конверсия сессии в purchase-сессию")
    axis.set_xlabel("")
    axis.set_ylabel("% сессий")
    _style_axis(axis)
    outputs.append(_save(fig, output_dir / "weekly_session_conversion.png"))

    retention["cohort_month"] = pd.to_datetime(retention["cohort_month"]).dt.strftime(
        "%Y-%m"
    )
    retention_matrix = retention.pivot(
        index="cohort_month",
        columns="months_since_first_purchase",
        values="retention_rate",
    )
    fig, axis = plt.subplots(figsize=(8.5, 4.6))
    image = axis.imshow(retention_matrix * 100, cmap="Blues", aspect="auto", vmin=0)
    axis.set_xticks(range(len(retention_matrix.columns)), retention_matrix.columns)
    axis.set_yticks(range(len(retention_matrix.index)), retention_matrix.index)
    axis.set_xlabel("Месяцев после первой наблюдаемой покупки")
    axis.set_ylabel("Когорта")
    axis.set_title("Purchase retention по когортам, %")
    for row_index, row in enumerate(retention_matrix.to_numpy()):
        for column_index, value in enumerate(row):
            if not np.isnan(value):
                axis.text(
                    column_index,
                    row_index,
                    f"{value:.1%}",
                    ha="center",
                    va="center",
                    fontsize=8,
                    color="white" if value > 0.5 else "#1f2937",
                )
    fig.colorbar(image, ax=axis, label="%")
    outputs.append(_save(fig, output_dir / "cohort_retention.png"))

    labels = {
        "view_without_cart": "Просмотр без корзины",
        "cart_without_purchase": "Корзина без покупки",
        "one_time_buyer": "Одна покупка",
        "repeat_buyer": "Повторный покупатель",
    }
    fig, axis = plt.subplots(figsize=(9, 4.8))
    segment_labels = [labels.get(value, value) for value in segments["user_segment"]]
    bars = axis.barh(segment_labels[::-1], segments["users_cnt"][::-1], color=COLORS[3])
    for bar, value in zip(bars, segments["users_cnt"][::-1], strict=True):
        axis.text(
            bar.get_width(),
            bar.get_y() + bar.get_height() / 2,
            f" {int(value):,}".replace(",", " "),
            va="center",
        )
    axis.set_title("Сегменты пользователей за наблюдаемый период")
    axis.set_xlabel("Пользователи")
    _style_axis(axis)
    outputs.append(_save(fig, output_dir / "user_segments.png"))

    fig, axis = plt.subplots(figsize=(9, 5.2))
    axis.scatter(
        products["view_sessions_cnt"],
        products["same_product_purchase_rate"] * 100,
        alpha=0.45,
        color=COLORS[2],
        edgecolors="none",
    )
    axis.set_xscale("log")
    axis.set_title("Высокий трафик и низкая same-product conversion")
    axis.set_xlabel("View-сессии товара, log scale")
    axis.set_ylabel("Ordered view→purchase, %")
    _style_axis(axis)
    outputs.append(_save(fig, output_dir / "product_conversion_scatter.png"))

    return outputs
