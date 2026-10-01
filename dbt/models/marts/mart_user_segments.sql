-- Grain: one row = one observed user.
-- Value is observed-period GMV, not lifetime value.
WITH user_activity AS (
    SELECT
        user_id,
        COUNT(*) AS sessions_cnt,
        COUNT(*) FILTER (WHERE views_cnt > 0) AS view_sessions_cnt,
        COUNT(*) FILTER (WHERE carts_cnt > 0) AS cart_sessions_cnt,
        COUNT(*) FILTER (WHERE purchase_flag = 1) AS purchase_sessions_cnt,
        SUM(gmv) AS observed_gmv,
        MIN(session_start) AS first_seen_at,
        MAX(session_start) AS last_seen_at
    FROM {{ ref('fct_sessions') }}
    GROUP BY user_id
)
SELECT
    *,
    CASE
        WHEN purchase_sessions_cnt >= 2 THEN 'repeat_buyer'
        WHEN purchase_sessions_cnt = 1 THEN 'one_time_buyer'
        WHEN cart_sessions_cnt > 0 THEN 'cart_without_purchase'
        ELSE 'view_without_cart'
    END AS user_segment
FROM user_activity
