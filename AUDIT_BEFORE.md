# Аудит до доработок

## Контекст

Репозиторий уже содержит сильную основу для портфолио-проекта Product / Data Analyst: ETL, DuckDB SQL-витрины, ноутбуки, DataLens dashboard, тесты и модель purchase propensity. При этом проекту не хватает методологической фиксации grain, data quality, ordered funnel, словаря метрик, документации источника данных и защиты от неправильной интерпретации ML-блока.

## Что уже сделано хорошо

- Есть воспроизводимый Python ETL из `data/raw/` в `data/processed/events_clean.parquet`.
- SQL-витрины построены в DuckDB и экспортируются в BI CSV.
- Есть `fct_events`, `fct_sessions`, `mart_funnel_daily`, `mart_retention`, `mart_product_conversion`.
- Есть pytest-тесты для config, ETL, SQL smoke, metrics и modeling.
- Есть Yandex DataLens dashboard screenshot и инструкция по ручной сборке.
- Большие данные исключены через `.gitignore`.
- README уже объясняет проект как аналитический кейс, а не только набор ноутбуков.

## Critical

- Нет формального документа об источнике данных: URL, open status, период, license status, ограничения выборки.
- Нет автоматического quality report по данным, хотя проект заявляет data quality.
- Не зафиксирован grain таблиц и витрин в отдельной документации.
- Funnel рассчитывается как агрегат событий, но не разделены unordered и ordered funnel.
- В README и отчетах есть KPI, но не все denominator и временные окна явно описаны.

## High

- Sessionization использует исходный `user_session`, а fallback-сессии строит по 30 минутам, но это правило не вынесено в отдельный документ.
- В ML-блоке нужно явно зафиксировать, что scoring использует уже наблюдаемое поведение внутри сессии и не является pre-session прогнозом.
- Нет checks на cardinality и возможное размножение строк после JOIN.
- Нет отдельного словаря метрик с формулами, grain, источниками и ограничениями.
- Нет experiment design для проверки продуктовых гипотез.

## Medium

- SQL-файлы лежат плоско в `sql/`, хотя проекту полезнее структура `staging/`, `quality/`, `marts/`, `metrics/`, `validation/`.
- Ноутбуки содержат часть аналитической логики, которую лучше держать в тестируемых функциях.
- Нет `scripts/build_project.py` и `scripts/verify_project.py` для единого запуска.
- `ruff` не указан в зависимостях, хотя ожидается проверка `python -m ruff check .`.
- Нет `.env.example`.

## Low

- Есть дублирующий screenshot: `assets/photo_2026-05-10_19-00-07.jpg` и `assets/dashboard_full_view.png`.
- Есть пустой `main.py`, который не несет пользы для демонстрации.
- README содержит placeholders для отдельных screenshots, которые стоит заменить при появлении отдельных графиков.

## Методологические риски

- Сумма historical revenue не должна называться LTV.
- Отсутствие повторной покупки не должно называться churn без явного временного окна.
- Propensity scoring не должен трактоваться как causal uplift.
- Dashboard numbers нужно сверять с SQL, особенно abandoned cart share, так как session-level и event-level denominators могут отличаться.

## Несогласованности README и кода

- README говорит о глубоком metric framework, но до доработки отсутствует полный `metric_dictionary.md`.
- README описывает DataLens-ready проект, но нужна явная документация CSV datasets и grain.
- README ссылается на аналитические результаты, но не показывает SQL validation queries для их перепроверки.

## Неподтвержденные утверждения

- Нельзя утверждать, что рекомендации увеличат revenue или снизят drop-off.
- Нельзя утверждать production-ready статус.
- Нельзя называть данные production-данными; это public open dataset.

## Дублирующийся код

- Sessionization logic повторяется в SQL и feature builder. Это допустимо для текущей архитектуры, но нужно зафиксировать правило и покрыть тестами.
- Funnel метрики частично считаются в SQL, частично в notebook; нужны тестируемые функции.

## Невоспроизводимые шаги

- Нет единой команды `python scripts/build_project.py`.
- Нет `python scripts/verify_project.py`.
- Нет документа, какие CSV должны попасть в `data/raw/`.
- BI dashboard нельзя собрать автоматически, поэтому инструкция и screenshots должны быть точными.

## Отсутствующие тесты

- Ordered funnel.
- Session boundary на 30 минутах.
- Retention denominator.
- ARPU/AOV.
- Merge cardinality.
- ML leakage feature check.
- Smoke test проекта.

## Вопросы интервьюера

- Что является grain каждой таблицы?
- Почему session timeout 30 минут?
- Чем ordered funnel отличается от unordered funnel?
- Как считается retention denominator?
- Почему модель не является causal uplift?
- Какие признаки могли бы давать leakage?
- Как проверить, что JOIN не размножает строки?
- Какие метрики dashboard пересчитываются из SQL?
- Что нельзя вывести из этого dataset?

## Приоритеты исправлений

- Critical: data source docs, data dictionary, quality report, grain/schema docs, ordered/unordered funnel.
- High: metric dictionary, sessionization docs, experiment design, ML limitations, reproducibility scripts.
- Medium: SQL directory organization, more tests, ruff setup.
- Low: cleanup recommendations and optional screenshot naming.
