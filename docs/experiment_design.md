# Experiment design

## Выбранная гипотеза

Проверить, снижает ли упрощенный checkout потери между `cart` и `purchase` для сессий с корзиной.

## Business hypothesis

Если уменьшить трение в checkout, часть пользователей с корзиной чаще завершит покупку.

## H0 / H1

- H0: новый checkout не меняет cart-to-purchase rate.
- H1: новый checkout меняет cart-to-purchase rate.

## Primary metric

Cart-to-purchase rate:

```text
purchase sessions / cart sessions
```

## Guardrail metrics

- GMV;
- avg purchase-session value до появления `order_id`;
- общая purchase conversion;
- доля технических ошибок checkout, если доступна;
- отмены или возвраты, если доступны.

## Diagnostic metrics

- cart sessions;
- checkout starts, если этап доступен;
- time to purchase;
- conversion by category/brand.

## Randomization unit

User-level randomization. Если нет стабильного user-level assignment, можно использовать session-level, но это слабее из-за повторных пользователей.

## Eligibility

Пользователи или сессии, где есть `cart` event.

## Assignment

50/50 control и treatment.

## Exposure

Пользователь считается exposed, если увидел checkout variant после добавления товара в корзину.

## MDE, alpha, power

Сценарный расчет:

- alpha: 0.05;
- power: 0.80;
- MDE: задается продуктовой командой, например `[X] п.п.`;
- baseline cart-to-purchase rate берется из текущего dashboard.

Текущих данных недостаточно для честного расчета sample size без assumptions о будущей дисперсии, traffic split и длительности эксперимента.

## Sample size и duration

Нужен сценарный расчет на основе:

- baseline conversion;
- выбранного MDE;
- дневного количества eligible sessions;
- допустимой длительности эксперимента.

## SRM

Проверить sample ratio mismatch:

```text
control users / treatment users ≈ planned split
```

## Decision rule

Решение принимается только если:

- primary metric статистически значимо изменился;
- guardrails не ухудшились;
- нет SRM;
- нет технических проблем exposure.

## Риски

- Сезонность и промо могут исказить результат.
- Повторные пользователи могут попадать в разные условия при session-level randomization.
- Изменение checkout может повлиять на качество заказов, а не только на conversion.
