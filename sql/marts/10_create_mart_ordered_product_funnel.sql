-- Grain: one row = one product_id x observed category/brand combination.
-- Same-product ordered sequence at session_key x product_id grain.
CREATE OR REPLACE TABLE mart_ordered_product_funnel AS
WITH product_sessions AS (
    SELECT
        session_key,
        product_id,
        ANY_VALUE(category_code) AS category_code,
        ANY_VALUE(brand) AS brand,
        MIN(event_time) FILTER (WHERE event_type = 'view') AS view_time
    FROM stg_sessionized_events
    GROUP BY session_key, product_id
),
valid_carts AS (
    SELECT
        events.session_key,
        events.product_id,
        MIN(events.event_time) AS cart_time
    FROM stg_sessionized_events AS events
    INNER JOIN product_sessions
        ON events.session_key = product_sessions.session_key
        AND events.product_id = product_sessions.product_id
    WHERE events.event_type = 'cart'
        AND events.event_time >= product_sessions.view_time
    GROUP BY events.session_key, events.product_id
),
valid_purchases AS (
    SELECT
        events.session_key,
        events.product_id,
        MIN(events.event_time) AS purchase_time
    FROM stg_sessionized_events AS events
    INNER JOIN valid_carts
        ON events.session_key = valid_carts.session_key
        AND events.product_id = valid_carts.product_id
    WHERE events.event_type = 'purchase'
        AND events.event_time >= valid_carts.cart_time
    GROUP BY events.session_key, events.product_id
)
SELECT
    product_sessions.product_id,
    product_sessions.category_code,
    product_sessions.brand,
    COUNT(*) FILTER (
        WHERE product_sessions.view_time IS NOT NULL
    ) AS view_sessions_cnt,
    COUNT(valid_carts.session_key) AS cart_after_view_sessions_cnt,
    COUNT(valid_purchases.session_key) AS purchase_after_cart_sessions_cnt,
    cart_after_view_sessions_cnt::DOUBLE
        / NULLIF(view_sessions_cnt, 0) AS same_product_view_to_cart_rate,
    purchase_after_cart_sessions_cnt::DOUBLE
        / NULLIF(cart_after_view_sessions_cnt, 0)
        AS same_product_cart_to_purchase_rate,
    purchase_after_cart_sessions_cnt::DOUBLE
        / NULLIF(view_sessions_cnt, 0) AS same_product_purchase_rate
FROM product_sessions
LEFT JOIN valid_carts
    ON product_sessions.session_key = valid_carts.session_key
    AND product_sessions.product_id = valid_carts.product_id
LEFT JOIN valid_purchases
    ON product_sessions.session_key = valid_purchases.session_key
    AND product_sessions.product_id = valid_purchases.product_id
GROUP BY
    product_sessions.product_id,
    product_sessions.category_code,
    product_sessions.brand;
