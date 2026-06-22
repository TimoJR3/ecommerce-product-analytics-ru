# Data dictionary

## `fct_events`

Grain: одна строка — одно очищенное событие.

| Поле | Тип | Бизнес-смысл | NULL допустим | Возможные аномалии | Использование |
|---|---|---|---|---|---|
| `event_time` | timestamp | Время события | Нет | пропуски, неверный формат, одинаковые timestamps | сортировка, sessionization, периоды |
| `event_date` | date | Дата события | Нет | неверное извлечение из timestamp | daily metrics, фильтры dashboard |
| `event_type` | string | Тип действия пользователя | Нет | неожиданные значения | funnel, retention, revenue |
| `product_id` | integer | Идентификатор товара | Для non-product событий возможно, для purchase нежелательно | purchase без товара | product conversion |
| `category_id` | integer | Идентификатор категории | Да | пропуски, высокая кардинальность | category diagnostics |
| `category_code` | string | Читаемый код категории | Да | пустые значения | dashboard filters, category conversion |
| `brand` | string | Бренд товара | Да | пустые значения, разные написания | brand conversion |
| `price` | float | Цена товара в событии | Нет | отрицательные значения, выбросы | revenue, AOV, GMV |
| `user_id` | integer | Идентификатор пользователя | Нет | пропуски | cohorts, retention, segmentation |
| `user_session` | string | Исходный ID сессии | Да | пустые значения, дубли между пользователями | sessionization |

## `fct_sessions`

Grain: одна строка — одна аналитическая сессия пользователя.

| Поле | Тип | Бизнес-смысл | NULL допустим | Возможные аномалии | Использование |
|---|---|---|---|---|---|
| `session_id` | string | Исходная или восстановленная сессия | Нет | коллизии ID без user_id | session-level metrics |
| `user_id` | integer | Пользователь сессии | Нет | пропуски | user history, segmentation |
| `session_start` | timestamp | Начало сессии | Нет | неверная сортировка | time split, dashboard |
| `session_end` | timestamp | Конец сессии | Нет | раньше start | duration |
| `events_cnt` | integer | Количество событий | Нет | размножение строк | session depth |
| `views_cnt` | integer | Просмотры в сессии | Нет | unexpected event names | funnel |
| `carts_cnt` | integer | Добавления в корзину | Нет | дубли | abandoned cart |
| `purchases_cnt` | integer | Покупки в сессии | Нет | дубли purchase events | conversion |
| `purchase_flag` | integer | Была ли покупка в сессии | Нет | leakage при ML | target |
| `revenue` | float | Выручка purchase events в сессии | Нет | двойной счет при JOIN | GMV |
| `session_duration_minutes` | integer | Длительность сессии | Нет | длинные выбросы | segmentation |
| `distinct_products_cnt` | integer | Уникальные товары | Нет | product_id missing | session depth |
| `distinct_categories_cnt` | integer | Уникальные категории | Нет | category_id missing | session depth |

## BI marts

| Таблица | Grain | Назначение |
|---|---|---|
| `mart_funnel_daily` | `event_date` x `category_code` x `brand` | Daily funnel и category/brand conversion |
| `mart_retention` | `cohort_month` x `order_month` | Cohort retention |
| `mart_product_conversion` | `product_id` x `category_code` x `brand` | Product conversion diagnostics |
| `datalens_sessions_summary.csv` | `session_date` x `session_depth_segment` | BI summary для session-level KPI |
| `datalens_propensity_deciles.csv` | `score_decile` | BI summary для propensity scoring |
