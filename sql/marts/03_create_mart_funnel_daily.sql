-- Grain: one row = one event_date x category_code x brand.
-- Purpose: daily unordered event funnel for BI and category/brand diagnostics.
CREATE OR REPLACE TABLE mart_funnel_daily AS
WITH daily_events AS (
    SELECT
        event_date,
        category_code,
        brand,
        SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) AS views_cnt,
        SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) AS carts_cnt,
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) AS purchases_cnt,
        SUM(
            CASE WHEN event_type = 'purchase' AND price > 0 THEN price ELSE 0 END
        ) AS gmv
    FROM fct_events
    GROUP BY
        event_date,
        category_code,
        brand
)
SELECT
    event_date,
    category_code,
    brand,
    views_cnt,
    carts_cnt,
    purchases_cnt,
    carts_cnt::DOUBLE / NULLIF(views_cnt, 0) AS event_cart_to_view_ratio,
    purchases_cnt::DOUBLE / NULLIF(carts_cnt, 0) AS event_purchase_to_cart_ratio,
    purchases_cnt::DOUBLE / NULLIF(views_cnt, 0) AS event_purchase_to_view_ratio,
    gmv
FROM daily_events;
