# E-commerce Product Analytics

Портфолио-проект продуктового аналитика: воспроизводимый анализ 20,7 млн raw-событий
cosmetics e-commerce за октябрь 2019 — февраль 2020. Проект разделяет event-level
отношения и ordered session funnel, проверяет качество данных и готовит витрины для
Power BI / DataLens.

## Задача

Бизнес-задача — найти главные потери в пути пользователя от просмотра товара до
покупки и определить сегменты для продуктовых экспериментов.

Ключевые вопросы:

1. Где расположен максимальный drop-off в последовательности view → cart → purchase?
2. Как меняются GMV и session purchase rate во времени?
3. Какая доля покупателей возвращается за второй purchase-сессией?
4. Как выглядит purchase retention когорт первой наблюдаемой покупки?
5. Какие пользовательские и товарные сегменты дают приоритетные точки роста?
6. Насколько исходные данные пригодны для этих выводов?

## Данные

Источник — публичный Kaggle dataset
[eCommerce Events History in Cosmetics Shop](https://www.kaggle.com/datasets/mkechinov/ecommerce-events-history-in-cosmetics-shop).
Пять CSV не хранятся в Git.

| Период | Raw-строки | Clean-события | Пользователи |
|---|---:|---:|---:|
| 2019-10-01 — 2020-02-29 | 20 692 840 | 19 583 618 | 1 639 358 |

Raw grain — одно событие. Основные поля: время, тип события, товар, категория,
бренд, цена, пользователь и исходная сессия. Полная документация:

- [источник и ограничения](docs/data_source.md);
- [словарь полей](docs/data_dictionary.md);
- [схема таблиц](docs/schema.md).

```mermaid
flowchart LR
    A["5 raw CSV"] --> B["events_clean.parquet"]
    B --> C["fct_events"]
    C --> D["stg_sessionized_events"]
    D --> E["fct_sessions"]
    C --> F["event-level marts"]
    D --> G["ordered funnel marts"]
    E --> H["retention / repeat / segments / daily KPI"]
    F --> I["BI CSV"]
    G --> I
    H --> I
```

## Стек

- Python, pandas, DuckDB и PyArrow;
- SQL для staging, marts, metrics, quality и validation;
- matplotlib для статических графиков;
- Jupyter для воспроизводимого аналитического рассказа;
- pytest и ruff для автоматических проверок;
- CSV-витрины для Power BI и Yandex DataLens.

Зависимости определены в `pyproject.toml`; `requirements.txt` — совместимый shortcut.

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

### Аудит прежних значений

| Показатель | Было | После проверки | Статус |
|---|---:|---:|---|
| Clean events | 19 583 618 | 19 583 618 | подтверждено |
| Distinct source `user_session` | 4 535 940 | 4 535 940 | подтверждено |
| Аналитические сессии | 4 537 808 | **4 537 810** | исправлена логика missing-session |
| Purchase / view events | 13,32% | 13,32% | подтверждено, переименовано в event ratio |
| Purchase / cart events | 22,75% | 22,75% | подтверждено, переименовано в event ratio |
| GMV | 6 348 267,70 | 6 348 267,70 | подтверждено |
| Repeat purchase | 89,65% | **21,09%** | пересчитано по purchase-сессиям |

13,32% и 22,75% арифметически корректны, но не являются ordered session
conversion: их числители и знаменатели — количества событий.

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

Полная сборка:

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
