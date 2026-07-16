# Метрики

Актуальные определения, grain, формулы и правила нулевого знаменателя находятся в
[metric_dictionary.md](metric_dictionary.md).

Ключевое различие:

- `event_purchase_to_view_ratio = purchase events / view events`;
- `event_purchase_to_cart_ratio = purchase events / cart events`;
- продуктовая конверсия строится только как ordered session funnel.

GMV — сумма положительных purchase prices. Средний чек доступен только как
`avg_purchase_session_value`, потому что в данных нет `order_id`.
