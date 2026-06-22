-- Grain: one row = one funnel step.
-- Purpose: ordered session-level funnel using the same source/fallback sessionization rule as fct_sessions.
WITH base_events AS (
    SELECT
        event_time,
        event_type,
        product_id,
        user_id,
        NULLIF(TRIM(CAST(user_session AS VARCHAR)), '') AS source_session_id,
        LAG(event_time) OVER (
            PARTITION BY user_id
            ORDER BY event_time, event_type, product_id
        ) AS previous_event_time
    FROM fct_events
),
marked_events AS (
    SELECT
        *,
        CASE
            WHEN source_session_id IS NULL
                AND (
                    previous_event_time IS NULL
                    OR DATE_DIFF('minute', previous_event_time, event_time) > 30
                )
                THEN 1
            ELSE 0
        END AS derived_session_start
    FROM base_events
),
ordered_events AS (
    SELECT
        CASE
            WHEN source_session_id IS NOT NULL THEN source_session_id
            ELSE CONCAT(
                'derived_',
                CAST(user_id AS VARCHAR),
                '_',
                CAST(
                    SUM(derived_session_start) OVER (
                        PARTITION BY user_id
                        ORDER BY event_time, event_type, product_id
                        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
                    ) AS VARCHAR
                )
            )
        END AS session_id,
        user_id,
        event_time,
        event_type
    FROM marked_events
),
step_times AS (
    SELECT
        session_id,
        user_id,
        MIN(CASE WHEN event_type = 'view' THEN event_time END) AS view_time,
        MIN(CASE WHEN event_type = 'cart' THEN event_time END) AS cart_time,
        MIN(CASE WHEN event_type = 'purchase' THEN event_time END) AS purchase_time
    FROM ordered_events
    GROUP BY session_id, user_id
)
SELECT 'view' AS step, COUNT(*) AS sessions_cnt
FROM step_times
WHERE view_time IS NOT NULL
UNION ALL
SELECT 'cart' AS step, COUNT(*) AS sessions_cnt
FROM step_times
WHERE view_time IS NOT NULL AND cart_time >= view_time
UNION ALL
SELECT 'purchase' AS step, COUNT(*) AS sessions_cnt
FROM step_times
WHERE view_time IS NOT NULL AND cart_time >= view_time AND purchase_time >= cart_time;
