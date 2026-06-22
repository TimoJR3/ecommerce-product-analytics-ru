# Словарь метрик

## Conversion

- Формула: `purchases_cnt / views_cnt`
- Числитель: purchase events
- Знаменатель: view events
- Grain: период, категория, бренд или товар
- Окно: выбранный период dashboard
- Источник: `mart_funnel_daily`, `mart_product_conversion`
- Бизнес-смысл: показывает, какая доля просмотров заканчивается покупкой
- Ограничения: event-level conversion не равна user-level conversion

## Step conversion

- Формула: `next_step_cnt / previous_step_cnt`
- Числитель: события или сессии следующего шага
- Знаменатель: события или сессии предыдущего шага
- Grain: funnel step
- Источник: SQL metrics и `mart_funnel_daily`
- Ограничения: unordered и ordered funnel дают разные значения

## Drop-off

- Формула: `1 - step_conversion`
- Бизнес-смысл: потери между шагами воронки
- Ограничения: высокий drop-off не доказывает причину отказа

## Доля сессий с корзиной без покупки

- Формула: `sessions_with_cart_without_purchase / sessions_with_cart`
- Числитель: сессии, где `carts_cnt > 0` и `purchases_cnt = 0`
- Знаменатель: сессии, где `carts_cnt > 0`
- Grain: период или сегмент сессий
- Источник: `fct_sessions`, `datalens_sessions_summary.csv`
- Бизнес-смысл: показывает долю корзин, не завершившихся покупкой в рамках аналитической сессии
- Ограничения: отличается от event-level `1 - purchases_cnt / carts_cnt`; эти метрики нельзя смешивать

## AOV

- Формула: `revenue / orders_cnt`
- Числитель: revenue по purchase events
- Знаменатель: purchase events
- Grain: период
- Источник: `fct_events`
- Ограничения: в данных нет отдельной order entity

## ARPU

- Формула: `revenue / active_users_cnt`
- Числитель: revenue
- Знаменатель: все активные пользователи
- Grain: период
- Источник: `fct_events`
- Ограничения: зависит от периода и состава активных пользователей

## ARPPU

- Формула: `revenue / paying_users_cnt`
- Числитель: revenue
- Знаменатель: пользователи с purchase
- Grain: период
- Источник: `fct_events`
- Ограничения: не является LTV

## Purchase frequency

- Формула: `orders_cnt / paying_users_cnt`
- Источник: `fct_events`
- Бизнес-смысл: среднее число purchase events на покупателя
- Ограничения: purchase event не всегда равен заказу

## Repeat purchase rate

- Формула: `repeat_buyers_cnt / buyers_cnt`
- Числитель: покупатели с 2+ purchase events
- Знаменатель: покупатели с 1+ purchase event
- Окно: должно задаваться явно
- Источник: `fct_events`
- Ограничения: без окна 30d это метрика за весь период

## Cohort retention

- Формула: `active_users / cohort_size`
- Числитель: пользователи когорты с purchase в order month
- Знаменатель: размер first-purchase cohort
- Источник: `mart_retention`
- Ограничения: описывает purchase retention, а не любую активность

## Revenue

- Формула: `SUM(price) WHERE event_type = 'purchase'`
- Источник: `fct_events`, `fct_sessions`
- Ограничения: не делать двойной счет после JOIN с event-level таблицами

## Orders

- Формула: `COUNT(*) WHERE event_type = 'purchase'`
- Источник: `fct_events`
- Ограничения: в данных нет отдельного order_id

## Active users

- Формула: `COUNT(DISTINCT user_id)`
- Источник: `fct_events`
- Ограничения: активность определяется наличием события
