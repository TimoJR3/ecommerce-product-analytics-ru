-- Grain: one row = full analyzed period.
-- Purpose: repeat purchase rate among users with at least one purchase.
WITH purchases_by_user AS (
    SELECT
        user_id,
        COUNT(*) AS purchases_cnt
    FROM fct_events
    WHERE event_type = 'purchase'
    GROUP BY user_id
)
SELECT
    COUNT(*) AS buyers_cnt,
    SUM(CASE WHEN purchases_cnt > 1 THEN 1 ELSE 0 END) AS repeat_buyers_cnt,
    repeat_buyers_cnt::DOUBLE / NULLIF(buyers_cnt, 0) AS repeat_purchase_rate
FROM purchases_by_user;
