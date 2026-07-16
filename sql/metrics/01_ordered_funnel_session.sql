-- Grain: one row = one ordered funnel step for the full period.
SELECT
    step_order,
    step,
    SUM(sessions_cnt) AS sessions_cnt,
    SUM(previous_step_sessions_cnt) AS previous_step_sessions_cnt,
    SUM(first_step_sessions_cnt) AS first_step_sessions_cnt,
    SUM(sessions_cnt)::DOUBLE / NULLIF(SUM(previous_step_sessions_cnt), 0)
        AS step_conversion_rate,
    SUM(sessions_cnt)::DOUBLE / NULLIF(SUM(first_step_sessions_cnt), 0)
        AS total_conversion_rate
FROM mart_ordered_funnel_daily
GROUP BY step_order, step
ORDER BY step_order;
