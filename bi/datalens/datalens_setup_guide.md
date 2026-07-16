# DataLens / Power BI: настройка v2

После `python scripts/build_project.py` в `data/marts/` создаются:

- `datalens_kpi_daily.csv`;
- `datalens_ordered_funnel_daily.csv`;
- `datalens_retention.csv`;
- `datalens_repeat_purchase.csv`;
- `datalens_user_segments.csv`;
- `datalens_ordered_product_funnel.csv`;
- `datalens_product_conversion.csv`;
- `datalens_sessions_summary.csv`.

Файлы совместимы с DataLens и Power BI. Они не коммитятся из-за размера.

## Правила расчёта

- Rate считается как `SUM(numerator) / NULLIF(SUM(denominator), 0)`.
- Для retention: `SUM(active_users) / SUM(cohort_size)`, не `AVG(retention_rate)`.
- Ordered funnel сортируется по `step_order`.
- GMV агрегируется через `SUM(gmv)`.
- `event_purchase_to_*_ratio` не переименовывается в conversion.
- В propensity chart `D1 = highest score`; выгружается только test period.

## Рекомендуемые листы

1. KPI: sessions, purchase sessions, all-session purchase rate, GMV.
2. Ordered funnel: sessions и drop-off по step.
3. Weekly trends: GMV и session purchase rate.
4. Retention heatmap: cohort month × month index.
5. Repeat purchase: observed и eligible 30-day rates.
6. Segments: users, purchase sessions, observed GMV.
7. Products: view sessions × same-product purchase rate.

Скриншот `docs/images/dashboard_overview.png` — прежний event-level prototype.
Его нельзя считать подтверждением session-level KPI v2; опубликованный dashboard
нужно обновить вручную и заменить screenshot.
