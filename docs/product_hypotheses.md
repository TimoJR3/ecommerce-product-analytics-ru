# Продуктовые гипотезы

## Гипотеза 1. Checkout friction

- Наблюдение: event-level cart-to-purchase drop-off и session-level доля сессий с корзиной без покупки высокие.
- Проблема: пользователи добавляют товары в корзину, но часть таких сессий не завершается покупкой.
- Гипотеза: часть пользователей теряется из-за условий покупки, цены, доставки или UX checkout.
- Изменение: проверить упрощение checkout и более явное отображение условий покупки.
- Target segment: сессии с `carts_cnt > 0` и `purchases_cnt = 0`.
- Primary metric: cart-to-purchase rate.
- Guardrails: GMV, avg purchase-session value, refunds/cancels при появлении данных.
- Ожидаемый механизм: снижение трения между корзиной и покупкой.
- Проверка: A/B-тест.
- Ограничения: dataset не содержит причин отказа.

## Гипотеза 2. Category diagnostics

- Наблюдение: conversion отличается между категориями.
- Проблема: агрегированная воронка скрывает слабые категории.
- Гипотеза: категории с высоким traffic и низкой conversion имеют проблемы с ассортиментом, карточками или ценой.
- Изменение: улучшить карточки и рекомендации в выбранных категориях.
- Target segment: top traffic categories with weak conversion.
- Primary metric: purchase conversion rate.
- Guardrails: GMV, views, ordered view→cart.
- Ожидаемый механизм: лучшее соответствие ожиданиям пользователя.
- Проверка: A/B-тест на выбранных категориях.
- Ограничения: нет данных о промо и наличии.

## Гипотеза 3. Repeat purchase activation

- Наблюдение: cohort retention снижается после первого месяца.
- Проблема: повторные покупки требуют отдельной работы.
- Гипотеза: коммуникация после первой покупки может повысить повторную активность.
- Изменение: сценарная коммуникация или рекомендации после первой покупки.
- Target segment: first-time buyers.
- Primary metric: repeat purchase rate 30d.
- Guardrails: unsubscribe rate, margin proxy при наличии данных.
- Ожидаемый механизм: напоминание и релевантное предложение после первого заказа.
- Проверка: A/B-тест или holdout.
- Ограничения: нет данных о коммуникациях.

## Гипотеза 4. Propensity prioritization

- Наблюдение: верхний дециль scoring концентрирует больше покупок.
- Проблема: не все сессии одинаково полезны для диагностики покупательского поведения.
- Гипотеза: propensity deciles помогут приоритизировать аналитические сценарии.
- Изменение: использовать дециль как segmentation signal.
- Target segment: high-score sessions.
- Primary metric: purchase rate по децилю.
- Guardrails: coverage, GMV, user experience metrics.
- Ожидаемый механизм: фокус на сессиях с сильным покупательским сигналом.
- Проверка: offline validation, затем эксперимент.
- Ограничения: scoring не доказывает causal uplift.
