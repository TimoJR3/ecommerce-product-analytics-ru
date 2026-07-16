-- Grain: one row = one table validation.
SELECT 'fct_events' AS table_name, COUNT(*) AS rows_cnt FROM fct_events
UNION ALL
SELECT 'stg_sessionized_events', COUNT(*) FROM stg_sessionized_events
UNION ALL
SELECT 'fct_sessions', COUNT(*) FROM fct_sessions
UNION ALL
SELECT 'mart_funnel_daily', COUNT(*) FROM mart_funnel_daily
UNION ALL
SELECT 'mart_retention', COUNT(*) FROM mart_retention
UNION ALL
SELECT 'mart_product_conversion', COUNT(*) FROM mart_product_conversion
UNION ALL
SELECT 'mart_kpi_daily', COUNT(*) FROM mart_kpi_daily
UNION ALL
SELECT 'mart_ordered_funnel_daily', COUNT(*) FROM mart_ordered_funnel_daily
UNION ALL
SELECT 'mart_repeat_purchase', COUNT(*) FROM mart_repeat_purchase
UNION ALL
SELECT 'mart_user_segment_summary', COUNT(*) FROM mart_user_segment_summary
UNION ALL
SELECT 'mart_ordered_product_funnel', COUNT(*) FROM mart_ordered_product_funnel;
