from __future__ import annotations

import pandas as pd


def safe_divide(numerator: float, denominator: float) -> float:
    if denominator == 0:
        return 0.0
    return float(numerator) / float(denominator)


def calculate_funnel_metrics(
    views_cnt: int,
    carts_cnt: int,
    purchases_cnt: int,
) -> dict[str, float]:
    return {
        "event_cart_to_view_ratio": safe_divide(carts_cnt, views_cnt),
        "event_purchase_to_cart_ratio": safe_divide(purchases_cnt, carts_cnt),
        "event_purchase_to_view_ratio": safe_divide(purchases_cnt, views_cnt),
    }


def calculate_repeat_purchase_rate(
    purchases_by_user: pd.DataFrame,
    user_column: str = "user_id",
    purchases_column: str = "purchase_sessions_cnt",
) -> float:
    if purchases_by_user.empty:
        return 0.0

    buyers = purchases_by_user[purchases_by_user[purchases_column] > 0]
    repeat_buyers = buyers[buyers[purchases_column] > 1]
    return safe_divide(len(repeat_buyers), len(buyers))


def calculate_abandoned_cart_share(
    sessions: pd.DataFrame,
    carts_column: str = "carts_cnt",
    purchases_column: str = "purchases_cnt",
) -> float:
    if sessions.empty:
        return 0.0

    sessions_with_cart = sessions[sessions[carts_column] > 0]
    abandoned_sessions = sessions_with_cart[sessions_with_cart[purchases_column] == 0]
    return safe_divide(len(abandoned_sessions), len(sessions_with_cart))


def calculate_aov(revenue: float, orders_cnt: int) -> float:
    return safe_divide(revenue, orders_cnt)


def calculate_average_purchase_session_value(
    gmv: float,
    purchase_sessions_cnt: int,
) -> float:
    return safe_divide(gmv, purchase_sessions_cnt)


def calculate_arpu(revenue: float, active_users_cnt: int) -> float:
    return safe_divide(revenue, active_users_cnt)


def calculate_arppu(revenue: float, paying_users_cnt: int) -> float:
    return safe_divide(revenue, paying_users_cnt)


def calculate_purchase_frequency(orders_cnt: int, paying_users_cnt: int) -> float:
    return safe_divide(orders_cnt, paying_users_cnt)
