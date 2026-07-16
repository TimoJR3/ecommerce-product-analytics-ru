# Словарь метрик

| Метрика | Формула | Grain / окно | Интерпретация |
|---|---|---|---|
| `events_cnt` | `COUNT(*)` | clean events | Число событий |
| `analytical_sessions_cnt` | `COUNT(DISTINCT session_key)` | full period | Source + derived sessions |
| `all_session_purchase_rate` | purchase sessions / all sessions | session, full period | Доля любых сессий с purchase |
| `ordered_view_to_cart` | valid cart sessions / view sessions | ordered session | Cart найден после view |
| `ordered_cart_to_purchase` | valid purchase sessions / valid cart sessions | ordered session | Purchase найден после cart |
| `ordered_view_to_purchase` | valid purchase sessions / view sessions | ordered session | Полная последовательность |
| `same_product_purchase_rate` | same-product valid purchase / same-product view | session × product | Последовательность одного товара |
| `event_purchase_to_view_ratio` | purchase events / view events | event | Диагностика, не session conversion |
| `event_purchase_to_cart_ratio` | purchase events / cart events | event | Диагностика, не session conversion |
| `gmv` | `SUM(price)` для `purchase AND price > 0` | выбранное окно | Gross merchandise value proxy |
| `purchase_sessions_cnt` | sessions с `purchase_flag=1` | session | Proxy числа заказов |
| `avg_purchase_session_value` | GMV / purchase sessions | окно | Proxy среднего чека |
| `repeat_purchase_rate_observed` | buyers с ≥2 purchase sessions / buyers | всё окно | Зависит от длины наблюдения |
| `repeat_purchase_rate_30d` | repeat ≤30d / eligible buyers | полное 30d окно | Сравнимая short-term метрика |
| `retention_rate` | active buyers / cohort size | cohort × month index | Calendar purchase retention |
| `weighted_m1_retention` | Σ M1 active / Σ cohort size | только полные когорты | Не mean-of-means |
| `abandoned_cart_share` | cart sessions без purchase / cart sessions | session | Не требует ordered view |
| `observed_gmv` | user GMV в датасете | user, 5 months | Не LTV |

## Нулевые знаменатели

SQL возвращает `NULL` через `NULLIF`; Python `safe_divide` возвращает `0.0`.
В BI всегда агрегируются числитель и знаменатель, после чего вычисляется rate.

## Запрещённые интерпретации

- `purchase_events` не называется orders.
- `GMV` не называется revenue или profit.
- `observed_gmv` не называется LTV.
- 13,32% и 22,75% не называются продуктовой конверсией.
