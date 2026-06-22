from __future__ import annotations

from collections.abc import Sequence

import pandas as pd

from ecommerce_analytics.metrics import safe_divide

DEFAULT_FUNNEL_STEPS = ["view", "cart", "purchase"]


def calculate_unordered_funnel(
    events: pd.DataFrame,
    unit_column: str,
    event_column: str = "event_type",
    steps: Sequence[str] = DEFAULT_FUNNEL_STEPS,
) -> pd.DataFrame:
    rows = []
    total_units = events[unit_column].nunique()

    for step in steps:
        units_cnt = events.loc[events[event_column] == step, unit_column].nunique()
        rows.append(
            {
                "step": step,
                "units_cnt": units_cnt,
                "step_conversion": safe_divide(units_cnt, rows[-1]["units_cnt"])
                if rows
                else 1.0,
                "total_conversion": safe_divide(units_cnt, total_units),
                "drop_off": 1
                - (
                    safe_divide(units_cnt, rows[-1]["units_cnt"])
                    if rows
                    else 1.0
                ),
            }
        )

    return pd.DataFrame(rows)


def calculate_ordered_funnel(
    events: pd.DataFrame,
    unit_column: str,
    time_column: str = "event_time",
    event_column: str = "event_type",
    steps: Sequence[str] = DEFAULT_FUNNEL_STEPS,
) -> pd.DataFrame:
    ordered_events = events.sort_values([unit_column, time_column]).copy()
    reached_units: set[object] = set(ordered_events[unit_column].dropna().unique())
    rows = []
    previous_units_cnt: int | None = None

    for step_index, step in enumerate(steps):
        step_units = set()
        for unit, unit_events in ordered_events[
            ordered_events[unit_column].isin(reached_units)
        ].groupby(unit_column, sort=False):
            step_position = _first_position_after_step(
                unit_events[event_column].tolist(),
                steps[: step_index + 1],
            )
            if step_position is not None:
                step_units.add(unit)

        units_cnt = len(step_units)
        rows.append(
            {
                "step": step,
                "units_cnt": units_cnt,
                "step_conversion": 1.0
                if previous_units_cnt is None
                else safe_divide(units_cnt, previous_units_cnt),
                "total_conversion": safe_divide(
                    units_cnt,
                    rows[0]["units_cnt"] if rows else units_cnt,
                ),
                "drop_off": 0.0
                if previous_units_cnt is None
                else 1 - safe_divide(units_cnt, previous_units_cnt),
            }
        )
        previous_units_cnt = units_cnt
        reached_units = step_units

    return pd.DataFrame(rows)


def _first_position_after_step(events: list[str], required_steps: Sequence[str]) -> int | None:
    cursor = 0
    for position, event in enumerate(events):
        if event == required_steps[cursor]:
            cursor += 1
            if cursor == len(required_steps):
                return position
    return None


def calculate_retention_denominator(
    cohort_data: pd.DataFrame,
    cohort_column: str = "cohort_month",
    user_column: str = "user_id",
) -> pd.DataFrame:
    return (
        cohort_data.groupby(cohort_column, as_index=False)[user_column]
        .nunique()
        .rename(columns={user_column: "cohort_size"})
    )


def check_merge_cardinality(
    left: pd.DataFrame,
    right: pd.DataFrame,
    keys: list[str],
    expected: str = "many_to_one",
) -> None:
    if expected == "many_to_one" and right.duplicated(keys).any():
        raise ValueError("Right table violates many-to-one merge cardinality.")
    if expected == "one_to_many" and left.duplicated(keys).any():
        raise ValueError("Left table violates one-to-many merge cardinality.")
    if expected == "one_to_one":
        if left.duplicated(keys).any() or right.duplicated(keys).any():
            raise ValueError("Tables violate one-to-one merge cardinality.")
