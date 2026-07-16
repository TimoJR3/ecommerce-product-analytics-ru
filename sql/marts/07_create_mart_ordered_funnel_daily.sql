-- Grain: one row = one session date x ordered funnel step.
-- A later valid cart/purchase restores a sequence after an early out-of-order event.
CREATE OR REPLACE TABLE mart_ordered_funnel_daily AS
WITH views AS (
    SELECT session_key, MIN(event_time) AS view_time
    FROM stg_sessionized_events
    WHERE event_type = 'view'
    GROUP BY session_key
),
carts AS (
    SELECT events.session_key, MIN(events.event_time) AS cart_time
    FROM stg_sessionized_events AS events
    INNER JOIN views USING (session_key)
    WHERE events.event_type = 'cart'
        AND events.event_time >= views.view_time
    GROUP BY events.session_key
),
purchases AS (
    SELECT events.session_key, MIN(events.event_time) AS purchase_time
    FROM stg_sessionized_events AS events
    INNER JOIN carts USING (session_key)
    WHERE events.event_type = 'purchase'
        AND events.event_time >= carts.cart_time
    GROUP BY events.session_key
),
daily AS (
    SELECT
        CAST(sessions.session_start AS DATE) AS session_date,
        COUNT(views.session_key) AS view_sessions_cnt,
        COUNT(carts.session_key) AS cart_sessions_cnt,
        COUNT(purchases.session_key) AS purchase_sessions_cnt
    FROM fct_sessions AS sessions
    LEFT JOIN views USING (session_key)
    LEFT JOIN carts USING (session_key)
    LEFT JOIN purchases USING (session_key)
    GROUP BY CAST(sessions.session_start AS DATE)
),
long_funnel AS (
    SELECT
        session_date,
        1 AS step_order,
        'view' AS step,
        view_sessions_cnt AS sessions_cnt,
        view_sessions_cnt AS previous_step_sessions_cnt,
        view_sessions_cnt AS first_step_sessions_cnt
    FROM daily
    UNION ALL
    SELECT
        session_date,
        2,
        'cart',
        cart_sessions_cnt,
        view_sessions_cnt,
        view_sessions_cnt
    FROM daily
    UNION ALL
    SELECT
        session_date,
        3,
        'purchase',
        purchase_sessions_cnt,
        cart_sessions_cnt,
        view_sessions_cnt
    FROM daily
)
SELECT
    session_date,
    step_order,
    step,
    sessions_cnt,
    previous_step_sessions_cnt,
    first_step_sessions_cnt,
    sessions_cnt::DOUBLE
        / NULLIF(previous_step_sessions_cnt, 0) AS step_conversion_rate,
    sessions_cnt::DOUBLE
        / NULLIF(first_step_sessions_cnt, 0) AS total_conversion_rate,
    1 - sessions_cnt::DOUBLE
        / NULLIF(previous_step_sessions_cnt, 0) AS drop_off_rate
FROM long_funnel
ORDER BY session_date, step_order;
