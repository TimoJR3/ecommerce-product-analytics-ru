-- Grain: one row = one quality check over cleaned/sessionized data.
WITH price_threshold AS (
    SELECT QUANTILE_CONT(price, 0.999) AS price_p999
    FROM fct_events
    WHERE price > 0
),
session_steps AS (
    SELECT
        session_key,
        MIN(event_time) FILTER (WHERE event_type = 'view') AS first_view,
        MIN(event_time) FILTER (WHERE event_type = 'cart') AS first_cart,
        MIN(event_time) FILTER (WHERE event_type = 'purchase') AS first_purchase
    FROM stg_sessionized_events
    GROUP BY session_key
)
SELECT 'missing_user_id' AS check_name, COUNT(*) AS bad_rows_cnt
FROM fct_events
WHERE user_id IS NULL
UNION ALL
SELECT 'missing_event_time', COUNT(*) FROM fct_events WHERE event_time IS NULL
UNION ALL
SELECT 'unexpected_event_type', COUNT(*)
FROM fct_events
WHERE event_type NOT IN ('view', 'cart', 'remove_from_cart', 'purchase')
UNION ALL
SELECT 'exact_duplicate_clean_events', COALESCE(SUM(duplicate_rows), 0)
FROM (
    SELECT COUNT(*) - 1 AS duplicate_rows
    FROM fct_events
    GROUP BY
        event_time,
        event_date,
        event_type,
        product_id,
        category_id,
        category_code,
        brand,
        price,
        user_id,
        user_session
    HAVING COUNT(*) > 1
) AS duplicate_groups
UNION ALL
SELECT 'negative_price', COUNT(*) FROM fct_events WHERE price < 0
UNION ALL
SELECT 'zero_price', COUNT(*) FROM fct_events WHERE price = 0
UNION ALL
SELECT 'price_above_p999', COUNT(*)
FROM fct_events, price_threshold
WHERE price > price_threshold.price_p999
UNION ALL
SELECT 'missing_category_code', COUNT(*)
FROM fct_events
WHERE category_code IS NULL OR TRIM(category_code) = ''
UNION ALL
SELECT 'missing_brand', COUNT(*)
FROM fct_events
WHERE brand IS NULL OR TRIM(brand) = ''
UNION ALL
SELECT 'purchase_without_source_session', COUNT(*)
FROM fct_events
WHERE event_type = 'purchase'
    AND (user_session IS NULL OR TRIM(CAST(user_session AS VARCHAR)) = '')
UNION ALL
SELECT 'duplicate_session_key', COUNT(*) - COUNT(DISTINCT session_key)
FROM fct_sessions
UNION ALL
SELECT 'sessions_longer_than_24h', COUNT(*)
FROM fct_sessions
WHERE session_duration_minutes > 1440
UNION ALL
SELECT 'earliest_steps_out_of_order', COUNT(*)
FROM session_steps
WHERE first_purchase IS NOT NULL
    AND (
        first_cart IS NULL
        OR first_view IS NULL
        OR first_cart < first_view
        OR first_purchase < first_cart
    );
