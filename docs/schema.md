# Схема данных

```mermaid
erDiagram
    FCT_EVENTS {
        timestamp event_time
        date event_date
        string event_type
        bigint product_id
        bigint user_id
        string user_session
        double price
    }
    STG_SESSIONIZED_EVENTS {
        string session_key
        string session_id
        string source_session_id
        string session_origin
        timestamp event_time
        bigint product_id
        bigint user_id
    }
    FCT_SESSIONS {
        string session_key PK
        bigint user_id
        timestamp session_start
        bigint events_cnt
        integer purchase_flag
        double gmv
    }
    MART_KPI_DAILY {
        date event_date
        bigint sessions_cnt
        bigint purchase_sessions_cnt
        double gmv
    }
    MART_ORDERED_FUNNEL_DAILY {
        date session_date
        string step
        bigint sessions_cnt
        bigint previous_step_sessions_cnt
    }
    MART_RETENTION {
        date cohort_month
        date order_month
        bigint active_users
        bigint cohort_size
    }
    MART_REPEAT_PURCHASE {
        date cohort_month
        bigint buyers_cnt
        bigint eligible_30d_buyers_cnt
    }
    MART_USER_SEGMENTS {
        bigint user_id PK
        string user_segment
        bigint purchase_sessions_cnt
        double observed_gmv
    }

    FCT_EVENTS ||--|| STG_SESSIONIZED_EVENTS : sessionized_as
    STG_SESSIONIZED_EVENTS }o--|| FCT_SESSIONS : belongs_to
    FCT_SESSIONS ||--o{ MART_KPI_DAILY : aggregates
    STG_SESSIONIZED_EVENTS ||--o{ MART_ORDERED_FUNNEL_DAILY : orders
    FCT_SESSIONS ||--o{ MART_RETENTION : cohorts
    FCT_SESSIONS ||--o{ MART_REPEAT_PURCHASE : repeats
    FCT_SESSIONS ||--o{ MART_USER_SEGMENTS : segments
```

Физическая база — `data/marts/ecommerce.duckdb`. Она генерируется локально и не
коммитится. SQL выполняется в порядке, заданном в
`src/ecommerce_analytics/build_marts.py`.
