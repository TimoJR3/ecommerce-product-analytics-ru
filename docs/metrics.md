# Metrics Framework

This document defines the main metrics used in the e-commerce product analytics project.

## Conversion Rate

Conversion rate measures the share of users, sessions, or events that reached a target action.

Examples:

- `purchase_conversion_rate = purchases_cnt / views_cnt`
- `cart_to_purchase_rate = purchases_cnt / carts_cnt`

## Retention

Retention measures whether users return or purchase again after an initial activity.

In this project, retention is focused on purchase cohorts.

## Cohort Retention

Cohort retention groups users by their first purchase month and tracks purchase activity in later months.

Core fields:

- `cohort_month`
- `order_month`
- `months_since_first_purchase`
- `active_users`
- `cohort_size`
- `retention_rate`

## Average Order Value

Average order value is an average purchase value. The exact denominator depends on the available order unit.

In event data, it can be approximated as:

```text
purchase revenue / purchase events
```

## Repeat Purchase Rate

Repeat purchase rate measures the share of buyers who purchased more than once in a defined window.

The window should be stated explicitly, for example 30 days.

## Churn

Churn is an analytical proxy for users who do not return or do not repeat purchase after a defined period.

This project does not claim measured churn reduction.

## Funnel Drop-Off

Funnel drop-off measures loss between product funnel steps.

Example:

```text
cart_drop_off = 1 - purchases_cnt / carts_cnt
```

Drop-off is useful for prioritizing where to investigate product, pricing, inventory, or traffic quality issues.
