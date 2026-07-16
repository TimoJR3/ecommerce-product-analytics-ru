# Бизнес-резюме

## Подтверждённые результаты

- 19 583 618 clean-событий и 4 537 810 аналитических сессий.
- GMV: 6 348 267,70; purchase-сессий: 155 617; это прокси заказов, а не истинный order count.
- Ordered funnel: 4 281 030 view-сессий → 724 984 cart-сессий → 100 939 purchase-сессий; view→purchase = 2,36%.
- Repeat purchase по отдельным purchase-сессиям: 21,09% за всё окно и 13,71% за 30 дней для 92 103 пользователей с полным окном.
- Взвешенный M1 retention полных когорт: 12,12%.

## Проверяемые продуктовые гипотезы

1. Упростить возврат в корзину и checkout для сегмента `cart_without_purchase` (288 701 пользователей). Primary metric: ordered cart→purchase; guardrails: ошибки оплаты, отмены и возвраты (нужны дополнительные данные).
2. Улучшить карточки и релевантность рекомендаций для сегмента `view_without_cart` (1 240 139). Primary metric: same-product view→cart; guardrails: GMV на сессию и доля нулевых цен.
3. Запустить персональное напоминание о повторной покупке после первой purchase-сессии. Primary metric: 30-day repeat purchase rate; guardrails: отписки и частота коммуникаций.
4. Разобрать товары с высоким трафиком и низкой same-product conversion по scatter-графику. Primary metric: purchase-after-cart sessions; guardrails: GMV и ассортиментная доступность.
5. Добавить в трекинг стабильный `order_id`, quantity, скидку и статус возврата. Primary metric: доля покупок с полным order context; это повысит достоверность AOV, repeat purchase и net revenue.

Uplift намеренно не указан: для него нужен эксперимент или квазиэксперимент.
