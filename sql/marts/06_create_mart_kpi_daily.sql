-- Grain: one row = one calendar date.
-- BI-ready numerators and denominators for sessions, events and GMV.
CREATE OR REPLACE TABLE mart_kpi_daily AS
WITH event_daily AS (
    SELECT
        event_date,
        COUNT(*) AS events_cnt,
        COUNT(DISTINCT user_id) AS active_users_cnt,
        COUNT(*) FILTER (WHERE event_type = 'view') AS views_cnt,
        COUNT(*) FILTER (WHERE event_type = 'cart') AS carts_cnt,
        COUNT(*) FILTER (WHERE event_type = 'purchase') AS purchase_events_cnt,
        SUM(
            CASE WHEN event_type = 'purchase' AND price > 0 THEN price ELSE 0 END
        ) AS gmv
    FROM fct_events
    GROUP BY event_date
),
session_daily AS (
    SELECT
        CAST(session_start AS DATE) AS event_date,
        COUNT(*) AS sessions_cnt,
        COUNT(*) FILTER (WHERE purchase_flag = 1) AS purchase_sessions_cnt,
        COUNT(*) FILTER (WHERE carts_cnt > 0) AS cart_sessions_cnt,
        COUNT(*) FILTER (
            WHERE carts_cnt > 0 AND purchase_flag = 0
        ) AS abandoned_cart_sessions_cnt
    FROM fct_sessions
    GROUP BY CAST(session_start AS DATE)
)
SELECT
    event_date,
    COALESCE(event_daily.events_cnt, 0) AS events_cnt,
    COALESCE(event_daily.active_users_cnt, 0) AS active_users_cnt,
    COALESCE(session_daily.sessions_cnt, 0) AS sessions_cnt,
    COALESCE(session_daily.cart_sessions_cnt, 0) AS cart_sessions_cnt,
    COALESCE(session_daily.purchase_sessions_cnt, 0) AS purchase_sessions_cnt,
    COALESCE(session_daily.abandoned_cart_sessions_cnt, 0) AS abandoned_cart_sessions_cnt,
    COALESCE(event_daily.views_cnt, 0) AS views_cnt,
    COALESCE(event_daily.carts_cnt, 0) AS carts_cnt,
    COALESCE(event_daily.purchase_events_cnt, 0) AS purchase_events_cnt,
    COALESCE(event_daily.gmv, 0) AS gmv,
    session_daily.purchase_sessions_cnt::DOUBLE
        / NULLIF(session_daily.sessions_cnt, 0) AS session_purchase_rate,
    event_daily.purchase_events_cnt::DOUBLE
        / NULLIF(event_daily.views_cnt, 0) AS event_purchase_to_view_ratio,
    event_daily.purchase_events_cnt::DOUBLE
        / NULLIF(event_daily.carts_cnt, 0) AS event_purchase_to_cart_ratio
-- FULL JOIN: a day can have events but no session starts (sessions crossing midnight).
FROM event_daily
FULL OUTER JOIN session_daily USING (event_date)
ORDER BY event_date;
