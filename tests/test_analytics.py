import pandas as pd
import pytest

from ecommerce_analytics.analytics import (
    calculate_ordered_funnel,
    calculate_retention_denominator,
    calculate_unordered_funnel,
    check_merge_cardinality,
)
from ecommerce_analytics.metrics import (
    calculate_aov,
    calculate_arppu,
    calculate_arpu,
    calculate_average_purchase_session_value,
    calculate_purchase_frequency,
)


def test_ordered_funnel_requires_sequence() -> None:
    events = pd.DataFrame(
        [
            {"unit_id": "a", "event_time": "2020-01-01 10:00", "event_type": "view"},
            {"unit_id": "a", "event_time": "2020-01-01 10:01", "event_type": "cart"},
            {"unit_id": "a", "event_time": "2020-01-01 10:02", "event_type": "purchase"},
            {"unit_id": "b", "event_time": "2020-01-01 10:00", "event_type": "cart"},
            {"unit_id": "b", "event_time": "2020-01-01 10:01", "event_type": "view"},
            {"unit_id": "b", "event_time": "2020-01-01 10:02", "event_type": "purchase"},
        ]
    )

    ordered = calculate_ordered_funnel(events, unit_column="unit_id")

    assert ordered.loc[ordered["step"] == "view", "units_cnt"].item() == 2
    assert ordered.loc[ordered["step"] == "cart", "units_cnt"].item() == 1
    assert ordered.loc[ordered["step"] == "purchase", "units_cnt"].item() == 1


def test_unordered_funnel_ignores_sequence() -> None:
    events = pd.DataFrame(
        [
            {"unit_id": "a", "event_type": "view"},
            {"unit_id": "a", "event_type": "purchase"},
            {"unit_id": "b", "event_type": "purchase"},
        ]
    )

    unordered = calculate_unordered_funnel(events, unit_column="unit_id")

    assert unordered.loc[unordered["step"] == "view", "units_cnt"].item() == 1
    assert unordered.loc[unordered["step"] == "purchase", "units_cnt"].item() == 2


def test_retention_denominator_counts_unique_users() -> None:
    data = pd.DataFrame(
        {
            "cohort_month": ["2020-01", "2020-01", "2020-01", "2020-02"],
            "user_id": [1, 1, 2, 3],
        }
    )

    denominator = calculate_retention_denominator(data)

    assert denominator.loc[denominator["cohort_month"] == "2020-01", "cohort_size"].item() == 2


def test_revenue_metrics() -> None:
    assert calculate_aov(100, 4) == 25
    assert calculate_arpu(100, 10) == 10
    assert calculate_arppu(100, 5) == 20
    assert calculate_purchase_frequency(8, 4) == 2
    assert calculate_average_purchase_session_value(100, 4) == 25


def test_ordered_funnel_can_recover_later_valid_sequence() -> None:
    events = pd.DataFrame(
        [
            {"unit_id": "a", "event_time": "2020-01-01 09:59", "event_type": "cart"},
            {"unit_id": "a", "event_time": "2020-01-01 10:00", "event_type": "view"},
            {"unit_id": "a", "event_time": "2020-01-01 10:01", "event_type": "cart"},
            {"unit_id": "a", "event_time": "2020-01-01 10:02", "event_type": "purchase"},
        ]
    )

    ordered = calculate_ordered_funnel(events, unit_column="unit_id")

    assert ordered["units_cnt"].tolist() == [1, 1, 1]


def test_merge_cardinality_detects_many_to_one_violation() -> None:
    left = pd.DataFrame({"id": [1, 2]})
    right = pd.DataFrame({"id": [1, 1], "value": [10, 20]})

    with pytest.raises(ValueError, match="many-to-one"):
        check_merge_cardinality(left, right, keys=["id"])
