-- Grain: one row = full analyzed period.
-- Purpose: revenue, orders, AOV, ARPU and ARPPU for the current event mart.
SELECT
    SUM(CASE WHEN event_type = 'purchase' THEN price ELSE 0 END) AS revenue,
    SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) AS orders_cnt,
    COUNT(DISTINCT user_id) AS active_users_cnt,
    COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN user_id END) AS paying_users_cnt,
    revenue / NULLIF(orders_cnt, 0) AS aov,
    revenue / NULLIF(active_users_cnt, 0) AS arpu,
    revenue / NULLIF(paying_users_cnt, 0) AS arppu
FROM fct_events;
