-- Grain: one row = one first-observed purchase cohort month x activity month.
-- Purchase activity is based on distinct purchase-session proxies.
-- The dataset is left- and right-censored: first observed is not lifetime first.
CREATE OR REPLACE TABLE mart_retention AS
WITH observation AS (
    SELECT MAX(session_start)::DATE AS observation_end
    FROM fct_sessions
),
purchase_sessions AS (
    SELECT
        user_id,
        session_key,
        DATE_TRUNC('month', session_start)::DATE AS order_month
    FROM fct_sessions
    WHERE purchase_flag = 1
),
first_purchases AS (
    SELECT
        user_id,
        MIN(order_month) AS cohort_month
    FROM purchase_sessions
    GROUP BY user_id
),
cohort_sizes AS (
    SELECT
        cohort_month,
        COUNT(*) AS cohort_size
    FROM first_purchases
    GROUP BY cohort_month
),
cohort_activity AS (
    SELECT DISTINCT
        first_purchases.cohort_month,
        purchase_sessions.order_month,
        purchase_sessions.user_id
    FROM purchase_sessions
    INNER JOIN first_purchases USING (user_id)
)
SELECT
    cohort_activity.cohort_month,
    cohort_activity.order_month,
    DATE_DIFF(
        'month',
        cohort_activity.cohort_month,
        cohort_activity.order_month
    ) AS months_since_first_purchase,
    COUNT(DISTINCT cohort_activity.user_id) AS active_users,
    cohort_sizes.cohort_size,
    active_users::DOUBLE / NULLIF(cohort_sizes.cohort_size, 0) AS retention_rate,
    observation.observation_end,
    CASE
        WHEN cohort_activity.order_month
            < DATE_TRUNC('month', observation.observation_end)::DATE
            THEN 1
        ELSE 0
    END AS complete_calendar_month_flag
FROM cohort_activity
INNER JOIN cohort_sizes USING (cohort_month)
CROSS JOIN observation
GROUP BY
    cohort_activity.cohort_month,
    cohort_activity.order_month,
    cohort_sizes.cohort_size,
    observation.observation_end;
