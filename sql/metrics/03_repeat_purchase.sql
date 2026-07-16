-- Grain: one row = full observed period.
-- Weighted rates use summed numerators and denominators, never mean-of-means.
SELECT
    SUM(buyers_cnt) AS buyers_cnt,
    SUM(repeat_buyers_total_cnt) AS repeat_buyers_total_cnt,
    SUM(repeat_buyers_total_cnt)::DOUBLE / NULLIF(SUM(buyers_cnt), 0)
        AS repeat_purchase_rate_observed,
    SUM(eligible_30d_buyers_cnt) AS eligible_30d_buyers_cnt,
    SUM(repeat_buyers_30d_cnt) AS repeat_buyers_30d_cnt,
    SUM(repeat_buyers_30d_cnt)::DOUBLE
        / NULLIF(SUM(eligible_30d_buyers_cnt), 0)
        AS repeat_purchase_rate_30d
FROM mart_repeat_purchase;
