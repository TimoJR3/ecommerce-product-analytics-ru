-- Grain: one row = one quality check.
-- Purpose: compact quality report directly from fct_events and fct_sessions.
SELECT 'missing_user_id' AS check_name, COUNT(*) AS bad_rows_cnt
FROM fct_events
WHERE user_id IS NULL
UNION ALL
SELECT 'missing_event_time', COUNT(*)
FROM fct_events
WHERE event_time IS NULL
UNION ALL
SELECT 'unexpected_event_type', COUNT(*)
FROM fct_events
WHERE event_type NOT IN ('view', 'cart', 'remove_from_cart', 'purchase')
UNION ALL
SELECT 'negative_price', COUNT(*)
FROM fct_events
WHERE price < 0
UNION ALL
SELECT 'purchase_without_product', COUNT(*)
FROM fct_events
WHERE event_type = 'purchase' AND product_id IS NULL
UNION ALL
SELECT 'purchase_without_user_or_session', COUNT(*)
FROM fct_events
WHERE event_type = 'purchase'
    AND (user_id IS NULL OR user_session IS NULL OR TRIM(CAST(user_session AS VARCHAR)) = '')
UNION ALL
SELECT 'sessions_without_start', COUNT(*)
FROM fct_sessions
WHERE session_start IS NULL;
