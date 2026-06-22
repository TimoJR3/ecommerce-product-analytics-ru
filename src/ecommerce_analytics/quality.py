from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

ALLOWED_EVENT_TYPES = {"view", "cart", "remove_from_cart", "purchase"}
EVENT_ID_COLUMNS = [
    "event_time",
    "event_type",
    "product_id",
    "category_id",
    "price",
    "user_id",
    "user_session",
]


def add_event_id(events: pd.DataFrame) -> pd.DataFrame:
    data = events.copy()
    data["event_id"] = data[EVENT_ID_COLUMNS].astype(str).agg("|".join, axis=1).map(
        lambda value: hashlib.sha256(value.encode("utf-8")).hexdigest()
    )
    return data


def run_quality_checks(events: pd.DataFrame) -> pd.DataFrame:
    checks = [
        (
            "missing_user_id",
            int(events["user_id"].isna().sum()) if "user_id" in events else len(events),
        ),
        (
            "missing_event_time",
            int(events["event_time"].isna().sum())
            if "event_time" in events
            else len(events),
        ),
        (
            "unexpected_event_type",
            int((~events["event_type"].isin(ALLOWED_EVENT_TYPES)).sum())
            if "event_type" in events
            else len(events),
        ),
        ("full_duplicates", int(events.duplicated().sum())),
        (
            "negative_revenue",
            int((events["price"] < 0).sum()) if "price" in events else len(events),
        ),
        (
            "purchase_without_product",
            int(
                (
                    (events["event_type"] == "purchase")
                    & events["product_id"].isna()
                ).sum()
            )
            if {"event_type", "product_id"}.issubset(events.columns)
            else len(events),
        ),
        (
            "purchase_without_user_or_session",
            int(
                (
                    (events["event_type"] == "purchase")
                    & (events["user_id"].isna() | events["user_session"].isna())
                ).sum()
            )
            if {"event_type", "user_id", "user_session"}.issubset(events.columns)
            else len(events),
        ),
    ]
    return pd.DataFrame(checks, columns=["check_name", "bad_rows_cnt"])


def check_event_id_conflicts(events: pd.DataFrame) -> int:
    if "event_id" not in events.columns:
        events = add_event_id(events)
    payload_columns = [column for column in events.columns if column != "event_id"]
    variants = events.groupby("event_id")[payload_columns].nunique(dropna=False)
    return int((variants.max(axis=1) > 1).sum())


def write_quality_report(
    checks: pd.DataFrame,
    output_path: Path,
    title: str = "Data quality report",
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"# {title}", "", "| Check | Bad rows |", "|---|---:|"]
    for row in checks.itertuples(index=False):
        lines.append(f"| {row.check_name} | {row.bad_rows_cnt} |")
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output_path
