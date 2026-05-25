# Product Funnel & Retention Command Center for E-commerce

## Project Overview

This portfolio project analyzes public e-commerce event data as a product analytics case. It covers the full path from raw events to business-facing outputs: ETL, SQL marts, sessionization, funnel analysis for `view -> cart -> purchase`, cohort retention, user segmentation, a baseline purchase propensity model, and a BI dashboard in Yandex DataLens.

The project is designed to look like an end-to-end analytics case rather than a collection of disconnected notebooks. The main goal is to show practical skills in SQL, Python, product metrics, dashboarding, and business interpretation.

## Product Context

The product context is an e-commerce store where users browse products, add items to cart, and sometimes complete purchases. The analysis focuses on understanding conversion losses, retention behavior, product/category performance, and session-level prioritization.

This is not a causal impact study. The dashboard and model describe observed patterns and support hypothesis generation.

## Business Questions

- Where do users drop off in the funnel?
- Which segments convert better?
- How does retention change by cohort?
- Which user/product segments should be prioritized?
- What hypotheses could be tested with A/B testing?
- Which metrics should be monitored regularly?

## Dataset and Assumptions

The project uses a public e-commerce event dataset. Raw files are not stored in the repository and should be placed manually into `data/raw/`.

Expected event columns:

- `event_time`
- `event_type`
- `product_id`
- `category_id`
- `category_code`
- `brand`
- `price`
- `user_id`
- `user_session`

Assumptions:

- Empty `user_session` values are handled with sessionization logic.
- Derived sessions start when the gap between user events is greater than 30 minutes.
- Large raw and processed files are excluded from Git.
- Any business recommendation should be validated with experiments or additional business context.

## Metrics Framework

The project uses the following product metrics:

- **Conversion rate**: the share of users, sessions, or events that reach a target action, such as purchase.
- **Retention**: the share of users who return or purchase again after an initial activity.
- **Cohort retention**: retention tracked by cohorts, usually grouped by first purchase month.
- **Average order value**: GMV divided by the number of purchase events or orders, depending on the available unit of analysis.
- **Repeat purchase rate**: the share of buyers who purchase more than once in a defined period.
- **Churn**: an analytical proxy for users who do not return or do not repeat purchase after a defined window.
- **Funnel drop-off**: the share of users or sessions lost between funnel steps, such as `cart -> purchase`.

More detail is documented in [docs/metrics.md](docs/metrics.md).

## Funnel Analysis

The funnel layer tracks how users move through the product journey:

```text
view -> cart -> purchase
```

The SQL layer calculates daily funnel metrics by `category_code` and `brand`, including views, cart events, purchases, conversion rates, and revenue.

Key artifact:

- [sql/03_create_mart_funnel_daily.sql](sql/03_create_mart_funnel_daily.sql)

Current calculated KPI snapshot from the dashboard:

- Purchase conversion rate: `13.32%`
- Cart-to-purchase rate: `22.75%`
- Abandoned cart share: `77.25%`
- GMV: `6,348,267.70`

## Retention and Cohort Analysis

Retention is calculated by first purchase month. The cohort mart tracks active buyers by cohort month, order month, months since first purchase, cohort size, and retention rate.

Key artifacts:

- [sql/04_create_mart_retention.sql](sql/04_create_mart_retention.sql)
- [notebooks/01_product_analysis.ipynb](notebooks/01_product_analysis.ipynb)

Separate cohort chart screenshot:

`[ADD COHORT CHART]`

This screenshot should show the retention heatmap or retention curve from the dashboard or notebook.

## Segmentation

The project includes behavioral segmentation for product analysis:

- new vs returning users;
- heavy browsers vs buyers;
- low / medium / high value buyers;
- categories and brands with high traffic but weak conversion.

These segments help move from aggregate KPI monitoring to product hypotheses: which users, products, categories, or brands need deeper analysis.

Separate segment comparison screenshot:

`[ADD SEGMENT COMPARISON SCREENSHOT]`

## Dashboard

The dashboard is built in Yandex DataLens and summarizes the analytical case in a business-facing format.

Main dashboard blocks:

- GMV;
- purchase conversion rate;
- cart-to-purchase rate;
- abandoned cart share;
- category conversion;
- categories and brands with high drop-off;
- cohort retention;
- retention curve by cohort;
- decile-based purchase propensity scoring quality.

![Yandex DataLens dashboard overview](docs/images/dashboard_overview.png)

Caption: the screenshot shows the main Yandex DataLens dashboard with KPI cards, category conversion, cohort retention, propensity deciles, and drop-off tables. It demonstrates that the project goes beyond notebooks and includes a business-facing BI layer, which is important for a Product/Data Analyst role.

DataLens setup guide:

- [bi/datalens/datalens_setup_guide.md](bi/datalens/datalens_setup_guide.md)

BI export script:

- [scripts/export_for_datalens.py](scripts/export_for_datalens.py)

## Key Insights

Based on currently calculated dashboard metrics:

1. The `cart -> purchase` step is a priority area because abandoned cart share is high.
2. Conversion differs by category and brand, so funnel analysis should not stop at the aggregate level.
3. Cohort retention drops after the first month, so repeat purchase behavior needs a dedicated follow-up analysis.
4. The top decile of purchase propensity scoring concentrates the highest share of purchases in the scored sessions.
5. Products with high views and low purchases should be checked for pricing, product page quality, availability, and promo mechanics.

No measured business uplift is claimed. These insights are analytical findings and hypothesis inputs.

## Recommendations

- Monitor funnel conversion and abandoned cart share regularly.
- Review categories and brands with high traffic and low conversion.
- Use cohort retention to identify where repeat-purchase work is needed.
- Use propensity deciles to prioritize communication or product hypotheses.
- Validate any intervention with A/B testing or additional data.

## How to Run

Install dependencies:

```powershell
pip install -r requirements.txt
```

Place raw CSV files into:

```text
data/raw/
```

Run the pipeline:

```powershell
python scripts/run_etl.py
python scripts/build_marts.py
python scripts/train_propensity_model.py
python scripts/export_for_datalens.py
python -m pytest
```

Open notebooks:

```powershell
jupyter notebook notebooks/01_product_analysis.ipynb
jupyter notebook notebooks/02_propensity_model.ipynb
```

## Repository Structure

```text
.
├── assets/                     # original screenshots and visual assets
├── bi/datalens/                # Yandex DataLens setup guide
├── data/
│   ├── raw/                    # raw CSV files, not committed
│   ├── processed/              # processed parquet files, not committed
│   └── marts/                  # DuckDB marts and BI exports, not committed
├── docs/
│   ├── images/                 # README-ready screenshots
│   └── metrics.md              # metric definitions
├── notebooks/                  # product analysis and model notebooks
├── reports/                    # dashboard spec, business summary, model metrics
├── scripts/                    # ETL, marts, model training, BI export
├── sql/                        # DuckDB SQL marts
├── src/ecommerce_analytics/    # reusable Python package
└── tests/                      # pytest tests
```

Key links:

- ETL: [src/ecommerce_analytics/etl.py](src/ecommerce_analytics/etl.py)
- Mart builder: [src/ecommerce_analytics/build_marts.py](src/ecommerce_analytics/build_marts.py)
- Feature engineering: [src/ecommerce_analytics/features.py](src/ecommerce_analytics/features.py)
- Modeling: [src/ecommerce_analytics/modeling.py](src/ecommerce_analytics/modeling.py)
- Business summary: [reports/final_business_summary.md](reports/final_business_summary.md)
- Dashboard specification: [reports/dashboard_spec.md](reports/dashboard_spec.md)

## Limitations

- The dataset is public and does not include full internal business context.
- Raw files are not stored in the repository.
- The analysis does not prove causal uplift.
- Dashboard findings are analytical and scenario-based.
- The effect of recommendations should be tested through experiments or additional data.
- Marketing campaigns, discounts, inventory, delivery conditions, and interface changes are not fully represented.

## Next Steps

- Add A/B-test design for key hypotheses.
- Extend the model without leakage.
- Add more user-level features.
- Automate BI mart refresh.
- Add separate screenshots for funnel, cohort retention, segmentation, and product conversion charts.

## Resume Bullets

Product Analyst Intern:

- Built an end-to-end e-commerce product analytics case covering funnel analysis, cohort retention, segmentation, and BI dashboarding.
- Designed product metrics for `view -> cart -> purchase`, abandoned carts, repeat purchase behavior, and category/brand conversion diagnostics.
- Translated dashboard findings into product hypotheses for checkout, category performance, retention, and A/B testing.

Data Analyst Intern:

- Built a DuckDB-based analytical layer with fact tables, sessionization logic, funnel marts, retention marts, and product conversion marts.
- Developed Python ETL, data checks, BI CSV exports, model features, and pytest coverage for the analytical pipeline.
- Trained and evaluated baseline purchase propensity models with time-based validation and top-decile scoring metrics.

## Interview Story

This project is an e-commerce product analytics case built from public event data. I started with raw CSV events, implemented ETL and data validation, then built a DuckDB SQL layer with event, session, funnel, retention, and product conversion marts. After that I created notebooks for KPI overview, funnel analysis, cohort retention, segmentation, and a baseline purchase propensity model. The final output is a Yandex DataLens dashboard that shows GMV, purchase conversion, cart-to-purchase conversion, abandoned carts, cohort retention, category drop-off, and model deciles. The project does not claim measured business uplift; instead, it turns observed product behavior into clear hypotheses that could be tested with A/B experiments or additional business data.
