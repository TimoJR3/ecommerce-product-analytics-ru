# E-commerce Product Analytics: где теряются покупатели

[![quality](https://github.com/TimoJR3/ecommerce-product-analytics-ru/actions/workflows/quality.yml/badge.svg)](https://github.com/TimoJR3/ecommerce-product-analytics-ru/actions/workflows/quality.yml)
![SQL](https://img.shields.io/badge/SQL-DuckDB-FFF000)
![dbt](https://img.shields.io/badge/dbt-models_%2B_tests-FF694B)
![Airflow](https://img.shields.io/badge/Airflow-DAG-017CEE)
![Python](https://img.shields.io/badge/Python-pandas-3776AB)

Продуктовый анализ **20,7 млн событий** интернет-магазина косметики
(1,6 млн пользователей, октябрь 2019 — февраль 2020): упорядоченная воронка сессий,
retention, повторные покупки, сегменты и приоритизация гипотез. Витрины собираются
в **dbt** с тестами данных, пайплайн оркестрируется **Airflow**, результаты
выгружаются в Power BI / Yandex DataLens.

**Роль:** Product / Data Analyst · **Стек:** SQL (DuckDB), dbt, Airflow, Python
(pandas, scikit-learn), Power BI / DataLens, pytest, GitHub Actions

![Ordered session funnel](reports/figures/ordered_session_funnel.png)

## Главное

| | |
|---|---|
| **Воронка сессий** | просмотр → корзина **16,9%**, корзина → покупка **13,9%**, сквозная **2,36%** |
| **Где теряем больше всего** | в абсолюте — на первом шаге (3,56 млн сессий ушли без корзины); в доле — после корзины (86% корзин не доходят до покупки) |
| **Повторные покупки** | 21,1% покупателей возвращаются за второй покупкой за всё окно, 13,7% — в течение 30 дней |
| **Retention M1** | 12,1% полных когорт покупают в следующем месяце |
| **GMV** | 6,35 млн за 5 месяцев, 155,6 тыс. сессий с покупкой, средняя сумма 40,79 |

**Сколько стоит улучшение воронки (сценарный расчёт, не прогноз).** Воронка
мультипликативная: рост любого шага на 5% (относительно) даёт те же +5% покупок —
около **+5 050 сессий с покупкой и +206 тыс. GMV (+3,2%)** за 5 месяцев. Значит,
выбор шага определяется стоимостью изменения. Сегмент «дошли до корзины и не купили»
(289 тыс. пользователей) в 4 раза меньше сегмента «только смотрели» (1,24 млн), и его
проще адресовать напоминаниями и упрощением оформления. Поэтому первая гипотеза для
A/B-теста — **корзина → покупка**.

Полный список гипотез с метриками и guardrails — в разделе [Рекомендации](#рекомендации).

## Как устроен пайплайн

```mermaid
flowchart LR
    A["5 CSV (Kaggle)"] -->|"ETL: дубли, цены, типы"| B["events_clean.parquet"]
    B --> C["dbt staging<br/>fct_events · stg_sessionized_events"]
    C --> D["dbt marts<br/>fct_sessions · funnel · retention<br/>repeat purchase · segments · KPI"]
    D -->|"dbt tests"| E{"данные валидны?"}
    E -->|да| F["CSV / parquet для BI"]
    F --> G["Power BI / DataLens"]
    D --> H["модель склонности к покупке"]
```

- **dbt** ([dbt/](dbt/)): 12 моделей и 37 тестов данных — уникальность ключей, допустимые
  значения, доли в [0, 1], воронка не растёт от шага к шагу, GMV сходится на уровне
  событий, сессий и дней.
- **Паритет:** тест [test_dbt_models.py](tests/test_dbt_models.py) собирает витрины
  dbt и исходными SQL-скриптами на одной выборке и сравнивает все 10 таблиц построчно.
- **Airflow** ([orchestration/dags](orchestration/dags/ecommerce_analytics_pipeline.py)):
  ETL → `dbt build` → выгрузки → модель и отчёты; при падении теста dbt выгрузка в BI
  не обновляется.
- **CI:** ruff, pytest, `dbt build` на синтетической выборке и проверка DAG на каждый push.

Тест сверки GMV нашёл реальную ошибку: дневная витрина KPI соединяла события и
сессии через INNER JOIN, и выручка дня, в котором не началось ни одной сессии
(сессия перешла через полночь), пропадала. Исправлено на FULL JOIN, добавлен
регрессионный тест.

## Задача

Найти главные потери в пути пользователя от просмотра товара до покупки и
определить сегменты для продуктовых экспериментов.

1. Где максимальный drop-off в последовательности view → cart → purchase?
2. Как меняются GMV и доля сессий с покупкой во времени?
3. Какая доля покупателей возвращается за второй покупкой?
4. Как выглядит retention когорт первой покупки?
5. Какие сегменты пользователей и товаров дают точки роста?
6. Насколько исходные данные пригодны для этих выводов?

## Данные

Источник — публичный Kaggle dataset
[eCommerce Events History in Cosmetics Shop](https://www.kaggle.com/datasets/mkechinov/ecommerce-events-history-in-cosmetics-shop).
Пять CSV не хранятся в Git.

| Период | Raw-строки | Clean-события | Пользователи |
|---|---:|---:|---:|
| 2019-10-01 — 2020-02-29 | 20 692 840 | 19 583 618 | 1 639 358 |

Документация: [источник и ограничения](docs/data_source.md),
[словарь полей](docs/data_dictionary.md), [схема таблиц](docs/schema.md),
[словарь метрик](docs/metric_dictionary.md).

## Методика

**Очистка.** ETL считает raw-строки и каждую причину исключения. Удалены 1 109 091
точный дубль и 131 строка с отрицательной ценой. Положительные ценовые выбросы выше
p99,9 = 230,16 сохранены и отмечены как диагностические.

**Сессии.** Непустой `user_session` сохраняется. Для 4 598 raw-событий без него
сессии строятся отдельно внутри пользователя: новый сеанс начинается только при
разрыве `> 30 минут`. Уникальный `session_key` включает пользователя, происхождение
и session id. Подробнее: [sessionization](docs/sessionization.md).

**Ordered funnel.** Для каждой сессии ищется первый view, затем первый cart не раньше
view и первый purchase не раньше cart. Раннее событие в неверном порядке не мешает
найти последующую валидную цепочку. Отдельная витрина применяет то же правило на
grain `session_key × product_id`.

**GMV и заказ.** GMV — сумма положительных цен purchase-событий. `order_id` в
источнике отсутствует, поэтому заказ обозначен как proxy purchase-сессии, а
`avg_purchase_session_value = GMV / purchase_sessions`.

**Repeat purchase.** Основная единица — отдельная purchase-сессия. Показаны метрика
за всё наблюдаемое окно и 30-дневная метрика только для покупателей, у которых
полностью наблюдаются 30 дней после первой purchase-сессии.

**Retention.** Когорта определяется месяцем первой наблюдаемой purchase-сессии.
Агрегаты считаются взвешенно: сумма активных пользователей / сумма размеров когорт.
Последний неполный календарный месяц помечен, left/right censoring указан явно.

Все определения и формулы: [словарь метрик](docs/metric_dictionary.md).

## Результаты

**Ловушка метрик.** Отношение событий purchase / cart = 22,75% выглядит как конверсия
корзины, но это не она: числитель и знаменатель — количества событий, а один
пользователь кладёт в корзину несколько товаров. Конверсия упорядоченных сессий
корзина → покупка — 13,92%. Поэтому в отчётах используются сессионные метрики, а
событийные отношения подписаны как event ratio.

### Канонические KPI

| KPI | Значение | Числитель / знаменатель |
|---|---:|---|
| Аналитические сессии | 4 537 810 | — |
| All-session purchase rate | 3,43% | 155 617 / 4 537 810 |
| Ordered view→cart | 16,93% | 724 984 / 4 281 030 |
| Ordered cart→purchase | 13,92% | 100 939 / 724 984 |
| Ordered view→purchase | 2,36% | 100 939 / 4 281 030 |
| GMV | 6 348 267,70 | положительные purchase prices |
| Avg purchase-session value | 40,79 | 6 348 267,70 / 155 617 |
| Repeat purchase, observed window | 21,09% | 23 303 / 110 518 |
| Repeat purchase, 30 days | 13,71% | 12 623 / 92 103 eligible |
| Weighted M1 retention | 12,12% | 8 778 / 72 418 complete cohorts |

Из 155 617 purchase-сессий только 100 939 содержат полную наблюдаемую
view→cart→purchase последовательность; остальные могли начаться до окна сессии,
идти по другому пути или иметь нарушенный event order.

Наибольшая абсолютная потеря — view→cart: 3 556 046 сессий. Самый высокий
относительный drop-off — cart→purchase: 86,08% валидных cart-сессий не достигают
покупки (против 83,07% на view→cart).

Пользовательские сегменты: 1 240 139 пользователей только просматривали товары,
288 701 дошли до корзины без покупки, 87 215 имеют одну purchase-сессию и 23 303 —
две или больше.

Машинно-читаемый источник чисел: [reports/kpi_snapshot.json](reports/kpi_snapshot.json).
Краткий вывод: [reports/final_business_summary.md](reports/final_business_summary.md).

## Визуализации

![Ordered session funnel](reports/figures/ordered_session_funnel.png)

![Weekly GMV](reports/figures/weekly_gmv.png)

![Weekly session conversion](reports/figures/weekly_session_conversion.png)

![Cohort retention](reports/figures/cohort_retention.png)

![User segments](reports/figures/user_segments.png)

![Product conversion opportunities](reports/figures/product_conversion_scatter.png)

Основной notebook:
[01_product_analysis.ipynb](notebooks/01_product_analysis.ipynb). Отдельный
[data-quality notebook](notebooks/03_data_quality.ipynb) воспроизводит контрольные
проверки. Существующий опубликованный DataLens screenshot в
[docs/images/dashboard_overview.png](docs/images/dashboard_overview.png) относится
к прежнему event-level prototype; новые CSV уже используют определения v2.

## Рекомендации

| Действие / гипотеза | Целевой сегмент | Primary metric | Guardrails |
|---|---|---|---|
| Упростить возврат в корзину и checkout | 288 701 cart-without-purchase users | ordered cart→purchase | payment errors, отмены, возвраты |
| Улучшить карточки и релевантность рекомендаций | 1 240 139 view-without-cart users | same-product view→cart | GMV/session, zero-price share |
| Напоминать о повторной покупке после первого purchase-сеанса | first-time buyers | 30-day repeat purchase | отписки, contact frequency |
| Исправить товары с высоким трафиком и низкой конверсией | high-traffic products | purchase-after-cart sessions | GMV, availability |
| Добавить `order_id`, quantity, discount и return status | все покупки | complete order context share | event loss / latency |

Ожидаемый uplift не выдумывается: каждую гипотезу нужно проверять A/B-тестом или
квазиэкспериментом. Шаблон измерения: [experiment_design.md](docs/experiment_design.md).

## Ограничения

- Нет `order_id`, quantity, скидок, себестоимости, статуса оплаты и возврата.
- Purchase-сессия — прокси заказа; GMV не равен net revenue.
- История ограничена пятью месяцами, поэтому первая покупка может быть не lifetime
  first purchase, а поздние когорты right-censored.
- `category_code` отсутствует у 19 240 686 clean-событий, `brand` — у 8 265 025;
  ассортиментные выводы смещены в сторону заполненных значений.
- У 36 190 source-сессий длительность превышает 24 часа. Они сохранены, потому что
  менять валидный исходный id без продуктовой спецификации нельзя.
- Нет данных об экспозиции интерфейса, маркетинговом канале, наличии товара и
  ошибках checkout — причинность по текущим данным установить нельзя.

Полный отчёт: [reports/data_quality_report.md](reports/data_quality_report.md).

## Запуск

Требуется Python 3.11+.

```bash
git clone https://github.com/TimoJR3/ecommerce-product-analytics-ru.git
cd ecommerce-product-analytics-ru
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[data,dev]"
```

Скачать исходные данные официальным Kaggle CLI:

```bash
kaggle datasets download \
  -d mkechinov/ecommerce-events-history-in-cosmetics-shop \
  -p data/raw --unzip
```

Полная сборка (SQL-скрипты):

```bash
python scripts/build_project.py
python scripts/build_notebooks.py
python scripts/execute_notebooks.py
```

Быстрая проверка без больших данных:

```bash
python scripts/verify_project.py
```

Полная regression-проверка на пяти CSV:

```bash
python scripts/verify_project.py --with-data
```

Отдельные этапы:

```bash
python scripts/run_etl.py
python scripts/build_marts.py
python scripts/generate_reports.py
python scripts/generate_visualizations.py
python scripts/export_for_datalens.py
```

Raw CSV, parquet, DuckDB и полные BI CSV игнорируются Git. Справочник BI-полей и
настройка DataLens: [bi/datalens/datalens_setup_guide.md](bi/datalens/datalens_setup_guide.md).

Сборка витрин через dbt (те же модели, плюс тесты данных):

```bash
python -m pip install -e ".[dbt]"
cd dbt
dbt build --profiles-dir .                       # полные данные из data/processed
dbt build --profiles-dir . --vars '{events_path: fixtures/sample_events.csv}'  # синтетическая выборка
dbt docs generate --profiles-dir . && dbt docs serve --profiles-dir .
```

Оркестрация в Airflow (локально в Docker):

```bash
docker compose -f orchestration/docker-compose.yml up --build
```

UI: `http://localhost:8080`, DAG `ecommerce_analytics_pipeline`.
