import pandas as pd

from ecommerce_analytics.metrics import (
    calculate_abandoned_cart_share,
    calculate_funnel_metrics,
    calculate_repeat_purchase_rate,
    safe_divide,
)


def test_safe_divide_returns_zero_for_zero_denominator() -> None:
    assert safe_divide(10, 0) == 0.0


def test_safe_divide_returns_ratio() -> None:
    assert safe_divide(2, 4) == 0.5


def test_calculate_funnel_metrics() -> None:
    metrics = calculate_funnel_metrics(views_cnt=100, carts_cnt=20, purchases_cnt=5)

    assert metrics["event_cart_to_view_ratio"] == 0.2
    assert metrics["event_purchase_to_cart_ratio"] == 0.25
    assert metrics["event_purchase_to_view_ratio"] == 0.05


def test_calculate_repeat_purchase_rate() -> None:
    purchases_by_user = pd.DataFrame(
        {
            "user_id": [1, 2, 3, 4],
            "purchase_sessions_cnt": [1, 2, 0, 3],
        }
    )

    assert calculate_repeat_purchase_rate(purchases_by_user) == 2 / 3


def test_calculate_abandoned_cart_share() -> None:
    sessions = pd.DataFrame(
        {
            "session_id": ["a", "b", "c", "d"],
            "carts_cnt": [1, 2, 0, 1],
            "purchases_cnt": [0, 1, 0, 0],
        }
    )

    assert calculate_abandoned_cart_share(sessions) == 2 / 3
