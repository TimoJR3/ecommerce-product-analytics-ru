-- Grain: one row = full observed period.
-- An order and AOV are represented by purchase-session proxies.
SELECT
    SUM(gmv) AS gmv,
    COUNT(*) FILTER (WHERE purchase_flag = 1) AS purchase_sessions_cnt,
    COUNT(DISTINCT user_id) AS observed_users_cnt,
    COUNT(DISTINCT user_id) FILTER (WHERE purchase_flag = 1) AS buyers_cnt,
    gmv / NULLIF(purchase_sessions_cnt, 0) AS avg_purchase_session_value,
    gmv / NULLIF(observed_users_cnt, 0) AS observed_gmv_per_user,
    gmv / NULLIF(buyers_cnt, 0) AS observed_gmv_per_buyer
FROM fct_sessions;
