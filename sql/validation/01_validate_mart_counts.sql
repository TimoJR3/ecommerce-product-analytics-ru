-- Grain: one row = one table validation.
-- Purpose: quick row-count validation after mart build.
SELECT 'fct_events' AS table_name, COUNT(*) AS rows_cnt FROM fct_events
UNION ALL
SELECT 'fct_sessions', COUNT(*) FROM fct_sessions
UNION ALL
SELECT 'mart_funnel_daily', COUNT(*) FROM mart_funnel_daily
UNION ALL
SELECT 'mart_retention', COUNT(*) FROM mart_retention
UNION ALL
SELECT 'mart_product_conversion', COUNT(*) FROM mart_product_conversion;
