-- Grain: one row = one analytical session_key.
-- Sessionization is defined once in stg_sessionized_events.
CREATE OR REPLACE TABLE fct_sessions AS
SELECT
    session_key,
    session_id,
    source_session_id,
    session_origin,
    user_id,
    MIN(event_time) AS session_start,
    MAX(event_time) AS session_end,
    COUNT(*) AS events_cnt,
    SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) AS views_cnt,
    SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) AS carts_cnt,
    SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) AS purchases_cnt,
    MAX(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) AS purchase_flag,
    SUM(CASE WHEN event_type = 'purchase' AND price > 0 THEN price ELSE 0 END) AS gmv,
    DATE_DIFF('minute', MIN(event_time), MAX(event_time)) AS session_duration_minutes,
    COUNT(DISTINCT product_id) AS distinct_products_cnt,
    COUNT(DISTINCT category_id) AS distinct_categories_cnt
FROM stg_sessionized_events
GROUP BY
    session_key,
    session_id,
    source_session_id,
    session_origin,
    user_id;
