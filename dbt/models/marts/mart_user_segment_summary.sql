SELECT
    user_segment,
    COUNT(*) AS users_cnt,
    SUM(sessions_cnt) AS sessions_cnt,
    SUM(purchase_sessions_cnt) AS purchase_sessions_cnt,
    SUM(observed_gmv) AS observed_gmv,
    AVG(observed_gmv) AS avg_observed_gmv_per_user
FROM {{ ref('mart_user_segments') }}
GROUP BY user_segment
ORDER BY users_cnt DESC
