-- Grain: one row = one cleaned event with one stable analytical session key.
-- Source sessions are preserved. Only events without user_session are sessionized
-- separately per user with a strict inactivity gap greater than 30 minutes.
CREATE OR REPLACE TABLE stg_sessionized_events AS
WITH source_events AS (
    SELECT
        *,
        NULLIF(TRIM(CAST(user_session AS VARCHAR)), '') AS source_session_id
    FROM fct_events
),
missing_session_events AS (
    SELECT
        *,
        LAG(event_time) OVER (
            PARTITION BY user_id
            ORDER BY event_time, event_type, product_id, category_id, price
        ) AS previous_missing_session_event_time
    FROM source_events
    WHERE source_session_id IS NULL
),
marked_missing_events AS (
    SELECT
        *,
        CASE
            WHEN previous_missing_session_event_time IS NULL
                OR DATE_DIFF(
                    'minute',
                    previous_missing_session_event_time,
                    event_time
                ) > 30
                THEN 1
            ELSE 0
        END AS derived_session_start
    FROM missing_session_events
),
derived_events AS (
    SELECT
        event_time,
        event_date,
        event_type,
        product_id,
        category_id,
        category_code,
        brand,
        price,
        user_id,
        source_session_id,
        CONCAT(
            'derived_',
            CAST(
                SUM(derived_session_start) OVER (
                    PARTITION BY user_id
                    ORDER BY event_time, event_type, product_id, category_id, price
                    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
                ) AS VARCHAR
            )
        ) AS session_id,
        'derived_timeout' AS session_origin
    FROM marked_missing_events
),
preserved_events AS (
    SELECT
        event_time,
        event_date,
        event_type,
        product_id,
        category_id,
        category_code,
        brand,
        price,
        user_id,
        source_session_id,
        source_session_id AS session_id,
        'source' AS session_origin
    FROM source_events
    WHERE source_session_id IS NOT NULL
),
combined AS (
    SELECT * FROM preserved_events
    UNION ALL
    SELECT * FROM derived_events
)
SELECT
    CONCAT(
        CAST(user_id AS VARCHAR),
        '::',
        session_origin,
        '::',
        session_id
    ) AS session_key,
    session_id,
    source_session_id,
    session_origin,
    event_time,
    event_date,
    event_type,
    product_id,
    category_id,
    category_code,
    brand,
    price,
    user_id
FROM combined;
