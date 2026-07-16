# Dashboard specification v2

## Filters

- Date.
- Category / brand только с отдельным значением «не заполнено».
- User segment.
- Product id.

## Page 1 — Executive KPI

Карточки:

- sessions: `SUM(sessions_cnt)`;
- purchase sessions: `SUM(purchase_sessions_cnt)`;
- session purchase rate: `SUM(purchase_sessions_cnt) / SUM(sessions_cnt)`;
- GMV: `SUM(gmv)`;
- avg purchase-session value: `SUM(gmv) / SUM(purchase_sessions_cnt)`.

Источники: `datalens_kpi_daily.csv`, `datalens_sessions_summary.csv`.

## Page 2 — Ordered funnel

- Dimension: `step`, sort by `step_order`.
- Measure: `SUM(sessions_cnt)`.
- Step rate: `SUM(sessions_cnt) / SUM(previous_step_sessions_cnt)`.
- Total rate: `SUM(sessions_cnt) / SUM(first_step_sessions_cnt)`.

Источник: `datalens_ordered_funnel_daily.csv`.

## Page 3 — Trends

- Weekly GMV.
- Weekly weighted session purchase rate.
- Показывать numerator и denominator в tooltip.

Источник: `datalens_kpi_daily.csv`.

## Page 4 — Retention / repeat

- Heatmap: cohort month × `months_since_first_purchase`.
- Retention: `SUM(active_users) / SUM(cohort_size)`.
- Исключать incomplete calendar month при сравнении.
- Repeat 30d: `SUM(repeat_buyers_30d_cnt) / SUM(eligible_30d_buyers_cnt)`.

Источники: `datalens_retention.csv`, `datalens_repeat_purchase.csv`.

## Page 5 — Segments / products

- Users and observed GMV by segment.
- Scatter: view sessions × same-product purchase rate.
- Table high-traffic / low-conversion products.

Источники: `datalens_user_segments.csv`,
`datalens_ordered_product_funnel.csv`.

## Required labels

- Event ratios always include the `event_` prefix.
- Purchase sessions are labeled «order proxy».
- Observed GMV is never labeled LTV.
- Current published screenshot is marked «event-level prototype».
