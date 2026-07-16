# Словарь данных

## Raw и `fct_events`

Grain: одно clean-событие.

| Поле | Тип | Определение | Допустимые значения / примечание |
|---|---|---|---|
| `event_time` | timestamp | Время события | UTC в исходных CSV |
| `event_date` | date | Дата события | Производное поле `fct_events` |
| `event_type` | string | Тип действия | `view`, `cart`, `remove_from_cart`, `purchase` |
| `product_id` | bigint | Идентификатор товара | Обязателен в clean-слое |
| `category_id` | bigint | Идентификатор категории | Может быть null |
| `category_code` | string | Иерархический код категории | Систематически неполон |
| `brand` | string | Бренд | Систематически неполон |
| `price` | double | Цена единицы в событии | Отрицательные строки исключены; zero сохранён |
| `user_id` | bigint | Идентификатор пользователя | Обязателен в clean-слое |
| `user_session` | string | Исходный session id | Может отсутствовать |

## `stg_sessionized_events`

Grain: одно clean-событие с аналитической сессией.

| Поле | Тип | Определение |
|---|---|---|
| `session_key` | string | Стабильный ключ `user_id::origin::session_id` |
| `session_id` | string | Исходный id или `derived_N` |
| `source_session_id` | string | Нормализованный исходный `user_session` |
| `session_origin` | string | `source` или `derived_timeout` |
| остальные поля | как `fct_events` | Payload события |

## `fct_sessions`

Grain: одна аналитическая `session_key`.

| Поле | Тип | Определение |
|---|---|---|
| `session_key` | string | Уникальный ключ сессии |
| `session_id` | string | Читаемый session id |
| `source_session_id` | string | Исходный id; null для восстановленной сессии |
| `session_origin` | string | Происхождение сессии |
| `user_id` | bigint | Пользователь |
| `session_start`, `session_end` | timestamp | Границы наблюдаемых событий сессии |
| `events_cnt` | bigint | Все события |
| `views_cnt` | bigint | View-события |
| `carts_cnt` | bigint | Cart-события |
| `purchases_cnt` | bigint | Purchase-события, не заказы |
| `purchase_flag` | integer | 1, если есть хотя бы один purchase |
| `gmv` | double | Сумма положительных purchase prices |
| `session_duration_minutes` | bigint | Разница между последним и первым событием |
| `distinct_products_cnt` | bigint | Уникальные товары |
| `distinct_categories_cnt` | bigint | Уникальные category_id |

## BI-витрины

| Таблица | Grain | Назначение |
|---|---|---|
| `mart_kpi_daily` | дата | Daily KPI с числителями и знаменателями |
| `mart_ordered_funnel_daily` | дата × этап | Ordered session funnel |
| `mart_funnel_daily` | дата × category × brand | Event-level diagnostics |
| `mart_retention` | cohort month × activity month | Purchase retention |
| `mart_repeat_purchase` | cohort month | Observed и 30-day repeat purchase |
| `mart_user_segments` | user | Сегмент и observed value |
| `mart_user_segment_summary` | сегмент | BI-агрегат сегментов |
| `mart_product_conversion` | product × category × brand | Event-level product ratios |
| `mart_ordered_product_funnel` | product × observed category/brand | Same-product ordered funnel |
