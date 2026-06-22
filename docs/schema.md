# Grain и схема данных

## Grain

- `fct_events`: одна строка — одно очищенное событие.
- `fct_sessions`: одна строка — одна аналитическая сессия пользователя.
- `mart_funnel_daily`: одна строка — один день x категория x бренд.
- `mart_retention`: одна строка — один cohort month x order month.
- `mart_product_conversion`: одна строка — один товар x категория x бренд.
- `datalens_sessions_summary.csv`: одна строка — один день x сегмент глубины сессии.
- `datalens_propensity_deciles.csv`: одна строка — один дециль скоринга.

## Mermaid schema

```mermaid
erDiagram
    FCT_EVENTS {
        timestamp event_time
        date event_date
        string event_type
        bigint product_id
        bigint category_id
        string category_code
        string brand
        double price
        bigint user_id
        string user_session
    }

    FCT_SESSIONS {
        string session_id
        bigint user_id
        timestamp session_start
        timestamp session_end
        bigint events_cnt
        bigint views_cnt
        bigint carts_cnt
        bigint purchases_cnt
        bigint purchase_flag
        double revenue
    }

    MART_FUNNEL_DAILY {
        date event_date
        string category_code
        string brand
        bigint views_cnt
        bigint carts_cnt
        bigint purchases_cnt
        double revenue
    }

    MART_RETENTION {
        date cohort_month
        date order_month
        bigint active_users
        bigint cohort_size
        double retention_rate
    }

    MART_PRODUCT_CONVERSION {
        bigint product_id
        string category_code
        string brand
        bigint views_cnt
        bigint purchases_cnt
        double conversion_rate
    }

    FCT_EVENTS ||--o{ FCT_SESSIONS : "sessionized by user_id and user_session"
    FCT_EVENTS ||--o{ MART_FUNNEL_DAILY : "aggregated"
    FCT_EVENTS ||--o{ MART_RETENTION : "purchase cohorts"
    FCT_EVENTS ||--o{ MART_PRODUCT_CONVERSION : "product aggregation"
```

## Cardinality checks

Проверки cardinality нужны перед JOIN:

- `fct_sessions` нужно соединять с `fct_events` только по `session_id` и `user_id`, если требуется детализация событий.
- Revenue нельзя суммировать после JOIN `fct_sessions -> fct_events`, если одна сессия размножается на события.
- Для product-level витрин grain должен оставаться `product_id` x `category_code` x `brand`.

Тест `test_merge_cardinality_detects_many_to_one_violation` проверяет базовую защиту от неожиданного размножения строк.
