-- Grain: one row = one first-observed purchase cohort month.
-- An order is proxied by a distinct session containing at least one purchase event.
CREATE OR REPLACE TABLE mart_repeat_purchase AS
WITH observation AS (
    SELECT MAX(session_start) AS observation_end
    FROM fct_sessions
),
ranked_purchase_sessions AS (
    SELECT
        user_id,
        session_key,
        session_start,
        ROW_NUMBER() OVER (
            PARTITION BY user_id
            ORDER BY session_start, session_key
        ) AS purchase_session_number
    FROM fct_sessions
    WHERE purchase_flag = 1
),
buyers AS (
    SELECT
        user_id,
        MIN(session_start) FILTER (
            WHERE purchase_session_number = 1
        ) AS first_purchase_session_at,
        MIN(session_start) FILTER (
            WHERE purchase_session_number = 2
        ) AS second_purchase_session_at,
        COUNT(*) AS purchase_sessions_cnt
    FROM ranked_purchase_sessions
    GROUP BY user_id
)
SELECT
    DATE_TRUNC('month', first_purchase_session_at)::DATE AS cohort_month,
    COUNT(*) AS buyers_cnt,
    COUNT(*) FILTER (WHERE purchase_sessions_cnt >= 2) AS repeat_buyers_total_cnt,
    repeat_buyers_total_cnt::DOUBLE
        / NULLIF(buyers_cnt, 0) AS repeat_purchase_rate_observed,
    COUNT(*) FILTER (
        WHERE first_purchase_session_at <= observation_end - INTERVAL '30 days'
    ) AS eligible_30d_buyers_cnt,
    COUNT(*) FILTER (
        WHERE first_purchase_session_at <= observation_end - INTERVAL '30 days'
            AND second_purchase_session_at
                <= first_purchase_session_at + INTERVAL '30 days'
    ) AS repeat_buyers_30d_cnt,
    repeat_buyers_30d_cnt::DOUBLE
        / NULLIF(eligible_30d_buyers_cnt, 0) AS repeat_purchase_rate_30d,
    observation_end::DATE AS observation_end
FROM buyers
CROSS JOIN observation
GROUP BY cohort_month, observation_end
ORDER BY cohort_month;
