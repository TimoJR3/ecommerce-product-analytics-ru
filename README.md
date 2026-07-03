# Product Funnel & Retention Command Center for E-commerce

## Что показывает проект

Проект показывает, как из сырых e-commerce событий собрать воспроизводимый аналитический контур для продуктовых решений. В фокусе — путь пользователя `view -> cart -> purchase`, потери на шагах воронки, retention покупательских когорт и различия между категориями, брендами и пользовательскими сегментами.

В репозитории есть SQL-витрины, Python ETL, проверки качества данных, notebooks для анализа, baseline scoring model и dashboard в Yandex DataLens. Выводы сформулированы как аналитические наблюдения и гипотезы, а не как доказанный бизнес-эффект.

## Что я сделал как аналитик

- Разобрал event-data и зафиксировал grain ключевых таблиц: события, сессии, дневная воронка, retention и product conversion.
- Спроектировал SQL-витрины для funnel, retention, revenue, repeat purchase и product/category diagnostics.
- Реализовал sessionization, data quality checks, BI exports и воспроизводимый pipeline на Python.
- Посчитал продуктовые метрики: conversion, cart-to-purchase, drop-off, cohort retention, repeat purchase и GMV.
- Собрал dashboard-слой и связал метрики с продуктовыми гипотезами для дальнейшей проверки.

## Какие задачи стажера покрывает проект

- **SQL-витрины** — staging, marts, metrics, quality и validation слои для DuckDB.
- **Расчет продуктовых метрик** — conversion, GMV, retention, repeat purchase и cart abandonment.
- **Funnel/drop-off** — анализ переходов `view -> cart -> purchase` на event-level и session-level.
- **Retention/cohort** — когорты по месяцу первой покупки и динамика удержания.
- **Dashboard** — BI-представление в Yandex DataLens с KPI, воронкой, retention и segment diagnostics.
- **Формулирование гипотез** — выводы переведены в проверяемые продуктовые гипотезы без заявления causal uplift.

## Ограничения анализа

- Это не causal analysis: расчеты описывают наблюдаемое поведение, но не доказывают причину изменений.
- Выводы требуют A/B-теста, дополнительных данных или качественного исследования перед продуктовым решением.
- Dashboard и модель помогают находить зоны внимания и гипотезы, а не доказывают коммерческий эффект.
- Проект не утверждает внедрение в бизнес, рост выручки или measured uplift.

## Обзор проекта

Это портфолио-проект по продуктовой аналитике e-commerce event-data. Проект показывает полный аналитический контур: ETL, SQL-витрины, sessionization, анализ воронки `view -> cart -> purchase`, cohort retention, сегментацию пользователей, baseline purchase propensity model и BI-dashboard в Yandex DataLens.

Цель проекта — показать не набор отдельных ноутбуков, а законченный аналитический кейс: от сырых событий до витрин, dashboard, модели скоринга и продуктовых выводов.

## Продуктовый контекст

Контекст проекта — e-commerce-продукт, где пользователи просматривают товары, добавляют их в корзину и иногда совершают покупку. Анализ сфокусирован на потерях воронки, удержании, различиях между категориями и брендами, а также приоритизации сессий по вероятности покупки.

Проект не является causal analysis. Dashboard и модель описывают наблюдаемое поведение и помогают формулировать гипотезы.

## Бизнес-вопросы

- Где пользователи теряются в воронке?
- Какие сегменты конвертируются лучше?
- Как меняется retention по когортам?
- Какие пользовательские и продуктовые сегменты стоит приоритизировать?
- Какие гипотезы можно проверить через A/B-тест?
- Какие метрики нужно мониторить регулярно?

## Данные и допущения

Используется публичный e-commerce event dataset. Сырые данные не хранятся в репозитории и должны быть помещены вручную в `data/raw/`.

Подробное описание источника:

- [docs/data_source.md](docs/data_source.md)
- [docs/data_dictionary.md](docs/data_dictionary.md)

Ожидаемые поля событий:

- `event_time`
- `event_type`
- `product_id`
- `category_id`
- `category_code`
- `brand`
- `price`
- `user_id`
- `user_session`

Допущения:

- Пустые значения `user_session` обрабатываются через sessionization.
- Производная сессия начинается, если разрыв между событиями пользователя больше 30 минут.
- Большие сырые и производные файлы исключены из Git.
- Любые бизнес-рекомендации требуют проверки через эксперимент или дополнительные данные.

## Фреймворк метрик

В проекте используются основные продуктовые метрики:

- **Conversion rate** — доля пользователей, сессий или событий, дошедших до целевого действия, например покупки.
- **Retention** — доля пользователей, которые возвращаются или покупают повторно после первой активности.
- **Cohort retention** — удержание по когортам, обычно сгруппированным по месяцу первой покупки.
- **Average order value** — средняя стоимость покупки; зависит от доступной единицы анализа.
- **Repeat purchase rate** — доля покупателей, совершивших повторную покупку за заданный период.
- **Churn** — аналитическая оценка пользователей, которые не вернулись или не совершили повторную покупку за заданное окно.
- **Funnel drop-off** — потери между шагами воронки, например `cart -> purchase`.
- **Доля сессий с корзиной без покупки** — session-level метрика: доля сессий с корзиной, где не было покупки. Ее нельзя смешивать с event-level drop-off `1 - purchases_cnt / carts_cnt`.

Подробные определения:

- [docs/metrics.md](docs/metrics.md)
- [docs/metric_dictionary.md](docs/metric_dictionary.md)

## Архитектура и grain

Проект разделен на event-level, session-level и mart-level слои. Grain каждой таблицы зафиксирован отдельно:

- [docs/schema.md](docs/schema.md)
- [docs/sessionization.md](docs/sessionization.md)

SQL-слой разложен по назначению:

- `sql/staging/` — очистка и нормализация event-level данных;
- `sql/marts/` — аналитические витрины для сессий, воронки, retention и product conversion;
- `sql/metrics/` — отдельные запросы для продуктовых метрик и sanity checks;
- `sql/quality/` — проверки аномалий и качества событий;
- `sql/validation/` — контрольные проверки собранных витрин.

## Data quality

Data quality слой проверяет обязательные поля, допустимые event names, дубли, отрицательные цены, purchase без товара и пропуски user/session.

Отчет:

- [reports/data_quality_report.md](reports/data_quality_report.md)

## Funnel analysis

Воронка описывает путь пользователя:

```text
view -> cart -> purchase
```

SQL-слой рассчитывает дневные метрики воронки по `category_code` и `brand`: просмотры, добавления в корзину, покупки, конверсии и выручку.

Ключевые артефакты:

- [sql/marts/03_create_mart_funnel_daily.sql](sql/marts/03_create_mart_funnel_daily.sql)
- [sql/metrics/01_ordered_funnel_session.sql](sql/metrics/01_ordered_funnel_session.sql)

Рассчитанный KPI-снимок из dashboard:

- Конверсия в покупку: `13,32%`
- Конверсия из корзины в покупку: `22,75%`
- Drop-off из корзины в покупку, event-level: `77,25%`
- Доля сессий с корзиной без покупки, session-level: `87,21%`
- GMV: `6 348 267,70`

## Retention и cohort analysis

Retention считается по месяцу первой покупки. Витрина когорт показывает активных покупателей по месяцу первой покупки, месяцу заказа, номеру месяца после первой покупки, размеру когорты и retention rate.

Ключевые артефакты:

- [sql/marts/04_create_mart_retention.sql](sql/marts/04_create_mart_retention.sql)
- [notebooks/01_product_analysis.ipynb](notebooks/01_product_analysis.ipynb)

![Cohort retention table and retention curve](docs/images/cohort_retention.png)

Подпись: screenshot показывает блок cohort retention из dashboard: таблицу удержания по месяцу первой покупки и retention curve по когортам. Для Product/Data Analyst это важно, потому что retention переводит разовые покупки в вопрос повторной ценности. По текущему снимку видно аналитическое наблюдение: удержание после первого месяца снижается, поэтому повторные покупки стоит разбирать отдельными гипотезами и проверками.

## Сегментация

В проекте используется поведенческая сегментация:

- новые и возвращающиеся пользователи;
- активные смотрящие без покупки и покупатели;
- покупатели низкой, средней и высокой ценности;
- категории и бренды с высоким traffic и слабой conversion.

Сегментация помогает перейти от агрегированных KPI к продуктовым гипотезам: какие пользователи, товары, категории или бренды требуют более глубокого анализа.

![Segment comparison dashboard panels](docs/images/segment_comparison.png)

Подпись: screenshot показывает сравнение категорий, товаров с высоким интересом и слабой покупкой, а также блоки dashboard для диагностики drop-off. Для Product/Data Analyst это важно, потому что средняя конверсия скрывает различия между сегментами. Осторожный вывод: категории и бренды с высоким traffic и низкой conversion стоит проверять на уровне цены, карточки товара, наличия и промо-механик.

## Dashboard

Dashboard собран в Yandex DataLens и показывает проект в бизнес-ориентированном формате.

Основные блоки dashboard:

- GMV;
- конверсия в покупку;
- конверсия из корзины в покупку;
- drop-off из корзины в покупку;
- доля сессий с корзиной без покупки;
- конверсия по категориям;
- категории и бренды с высоким drop-off;
- cohort retention;
- кривая удержания по когортам;
- качество purchase propensity scoring по децилям.

![Обзор dashboard в Yandex DataLens](docs/images/dashboard_overview.png)

Подпись: screenshot показывает основной dashboard в Yandex DataLens: KPI-карточки, конверсию по категориям, cohort retention, децильный график скоринга и таблицы drop-off. Это подтверждает, что проект не ограничивается notebooks и включает BI-слой, важный для роли Product/Data Analyst. Dashboard помогает быстро увидеть зоны диагностики, но сам по себе не доказывает причинный эффект изменений.

Инструкция по сборке в Yandex DataLens:

- [bi/datalens/datalens_setup_guide.md](bi/datalens/datalens_setup_guide.md)

Скрипт экспорта BI-данных:

- [scripts/export_for_datalens.py](scripts/export_for_datalens.py)

## Ключевые выводы

На основе рассчитанных метрик dashboard:

1. Зона `cart -> purchase` является приоритетной, потому что event-level drop-off из корзины в покупку и доля сессий с корзиной без покупки высокие.
2. Конверсия отличается по категориям и брендам, поэтому анализ не должен останавливаться на агрегированном уровне.
3. Cohort retention снижается после первого месяца, поэтому повторные покупки требуют отдельного анализа.
4. Верхний дециль purchase propensity scoring концентрирует наибольшую долю покупок среди оцененных сессий.
5. Товары с высоким числом просмотров и низким числом покупок требуют проверки цены, карточек товара, наличия и промо-механик.

Проект не заявляет измеренный бизнес-эффект. Эти выводы являются аналитическими наблюдениями и основой для гипотез.

## Рекомендации

- Регулярно мониторить funnel conversion, event-level cart-to-purchase drop-off и session-level долю сессий с корзиной без покупки.
- Отдельно разбирать категории и бренды с высоким traffic и низкой conversion.
- Использовать cohort retention для поиска зон работы с повторными покупками.
- Использовать propensity deciles для аналитической приоритизации гипотез и диагностики сессий.
- Проверять любые изменения через A/B-тест или дополнительные данные.

Продуктовые гипотезы и дизайн эксперимента:

- [docs/product_hypotheses.md](docs/product_hypotheses.md)
- [docs/experiment_design.md](docs/experiment_design.md)

## Как запустить

Установить зависимости:

```powershell
pip install -r requirements.txt
```

Положить сырые CSV-файлы в:

```text
data/raw/
```

Сырые данные не коммитятся в Git из-за размера. После добавления raw CSV pipeline создает processed-файлы, DuckDB marts и CSV-экспорты для Yandex DataLens в `data/processed/` и `data/marts/`.

Запустить pipeline:

```powershell
python scripts/build_project.py
python scripts/verify_project.py
```

Или по шагам:

```powershell
python scripts/run_etl.py
python scripts/build_marts.py
python scripts/train_propensity_model.py
python scripts/export_for_datalens.py
python -m pytest
python -m ruff check .
```

`scripts/verify_project.py` запускает pytest-проверки проекта. Линтер запускается отдельно командой `python -m ruff check .`.

Открыть ноутбуки:

```powershell
jupyter notebook notebooks/01_product_analysis.ipynb
jupyter notebook notebooks/02_propensity_model.ipynb
```

## Структура репозитория

```text
.
├── assets/                     # исходные screenshots и визуальные материалы
├── bi/datalens/                # инструкция по Yandex DataLens
├── data/
│   ├── raw/                    # сырые CSV, не коммитятся
│   ├── processed/              # processed parquet, не коммитится
│   └── marts/                  # DuckDB marts и BI-экспорты, не коммитятся
├── docs/
│   ├── images/                 # screenshots для README
│   └── metrics.md              # определения метрик
├── notebooks/                  # продуктовый анализ и модель
├── reports/                    # dashboard spec, бизнес-резюме, метрики модели
├── scripts/                    # ETL, витрины, обучение модели, BI export
├── sql/                        # SQL-витрины DuckDB
├── src/ecommerce_analytics/    # Python-пакет проекта
└── tests/                      # pytest-тесты
```

Ключевые ссылки:

- ETL: [src/ecommerce_analytics/etl.py](src/ecommerce_analytics/etl.py)
- Сборка витрин: [src/ecommerce_analytics/build_marts.py](src/ecommerce_analytics/build_marts.py)
- Feature engineering: [src/ecommerce_analytics/features.py](src/ecommerce_analytics/features.py)
- Modeling: [src/ecommerce_analytics/modeling.py](src/ecommerce_analytics/modeling.py)
- Бизнес-резюме: [reports/final_business_summary.md](reports/final_business_summary.md)
- Спецификация dashboard: [reports/dashboard_spec.md](reports/dashboard_spec.md)
- Подготовка к интервью: [docs/interview_defense.md](docs/interview_defense.md)

## Ограничения

- Dataset публичный и не содержит полного внутреннего бизнес-контекста.
- Сырые файлы не хранятся в репозитории.
- Анализ не доказывает causal uplift.
- Dashboard показывает аналитические и сценарные выводы.
- Эффект рекомендаций нужно проверять через эксперимент или дополнительные данные.
- Маркетинговые кампании, скидки, остатки, доставка и изменения интерфейса не представлены полностью.

## Дальнейшие шаги

- Расширить дизайн экспериментов для ключевых гипотез.
- Развить модель без leakage и расширить набор user-level features.
- Автоматизировать обновление BI-витрин.
- Расширить dashboard views для funnel и product conversion diagnostics.

Важно по модели: текущий скоринг использует признаки полной сессии, поэтому подходит для постсессионной аналитической диагностики и сравнения децилей. Для real-time приоритизации до покупки нужно собрать отдельный набор признаков только из событий, доступных на момент скоринга.

## Формулировки для резюме

Для стажировки Product Analyst:

- Собрал end-to-end e-commerce analytics case: funnel analysis, cohort retention, segmentation и BI-dashboard.
- Спроектировал продуктовые метрики для `view -> cart -> purchase`, cart drop-off, repeat purchase behavior и category/brand conversion diagnostics.
- Перевел выводы dashboard в продуктовые гипотезы по checkout, категориям, удержанию и A/B-тестам.

Для стажировки Data Analyst:

- Построил аналитический слой в DuckDB: fact tables, sessionization, funnel marts, retention marts и product conversion marts.
- Реализовал Python ETL, data checks, BI CSV exports, model features и pytest-покрытие аналитического pipeline.
- Обучил и оценил baseline purchase propensity models с time-based validation и top-decile scoring metrics.

## Рассказ о проекте на интервью

Это e-commerce product analytics case на публичных event-data. Я начал с сырых CSV-событий, реализовал ETL и проверки данных, затем построил SQL-слой в DuckDB: events, sessions, funnel, retention и product conversion marts. После этого подготовил notebooks для KPI overview, funnel analysis, cohort retention, segmentation и baseline purchase propensity model. Финальный результат — dashboard в Yandex DataLens, который показывает GMV, конверсию в покупку, cart-to-purchase conversion, cart drop-off, cohort retention, category drop-off и model deciles. Проект не заявляет измеренный бизнес-эффект: он превращает наблюдаемое поведение пользователей в понятные продуктовые гипотезы, которые можно проверять через A/B-тесты или дополнительные данные.
