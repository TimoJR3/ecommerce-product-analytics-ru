import pandas as pd

from ecommerce_analytics.quality import (
    add_event_id,
    check_event_id_conflicts,
    run_quality_checks,
)


def test_quality_checks_detect_bad_rows() -> None:
    events = pd.DataFrame(
        [
            {
                "event_time": pd.NaT,
                "event_type": "bad_event",
                "product_id": None,
                "category_id": 1,
                "price": -1.0,
                "user_id": None,
                "user_session": None,
            },
            {
                "event_time": "2020-01-01",
                "event_type": "purchase",
                "product_id": None,
                "category_id": 1,
                "price": 10.0,
                "user_id": 1,
                "user_session": None,
            },
        ]
    )

    checks = run_quality_checks(events)
    values = dict(zip(checks["check_name"], checks["bad_rows_cnt"], strict=False))

    assert values["missing_user_id"] == 1
    assert values["missing_event_time"] == 1
    assert values["unexpected_event_type"] == 1
    assert values["negative_revenue"] == 1
    assert values["purchase_without_product"] == 1
    assert values["purchase_without_user_or_session"] == 1


def test_event_id_is_reproducible() -> None:
    events = pd.DataFrame(
        [
            {
                "event_time": "2020-01-01",
                "event_type": "view",
                "product_id": 1,
                "category_id": 1,
                "price": 10.0,
                "user_id": 1,
                "user_session": "s1",
            }
        ]
    )

    first = add_event_id(events)
    second = add_event_id(events)

    assert first["event_id"].item() == second["event_id"].item()


def test_event_id_conflict_count_is_zero_for_generated_ids() -> None:
    events = pd.DataFrame(
        [
            {
                "event_time": "2020-01-01",
                "event_type": "view",
                "product_id": 1,
                "category_id": 1,
                "price": 10.0,
                "user_id": 1,
                "user_session": "s1",
            }
        ]
    )

    assert check_event_id_conflicts(add_event_id(events)) == 0
