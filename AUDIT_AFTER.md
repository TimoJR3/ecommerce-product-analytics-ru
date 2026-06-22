# Аудит после доработок

## Итог

Проект стал методологически сильнее и лучше подходит для демонстрации на стажировку Product / Data Analyst. Были закрыты Critical / High / Medium проблемы из первичного аудита: добавлены документы по источнику данных, grain, data dictionary, sessionization, metric dictionary, product hypotheses, experiment design, data quality report, ordered funnel, дополнительные тесты и reproducibility scripts.

## Соответствие README коду

- README ссылается на существующие файлы.
- Все image links в README проверены.
- Числа в README соответствуют текущему dashboard/KPI snapshot:
  - GMV: 6 348 267,70;
  - conversion в покупку: 13,32%;
  - cart-to-purchase: 22,75%;
  - event-level cart-to-purchase drop-off: 77,25%;
  - session-level доля сессий с корзиной без покупки: 87,21%.
- README явно указывает ограничения и не заявляет measured uplift.

## SQL grain

- `sql/staging/01_create_fct_events.sql`: grain = одно событие.
- `sql/marts/02_create_fct_sessions.sql`: grain = одна аналитическая сессия.
- `sql/marts/03_create_mart_funnel_daily.sql`: grain = день x категория x бренд.
- `sql/marts/04_create_mart_retention.sql`: grain = cohort month x order month.
- `sql/marts/05_create_mart_product_conversion.sql`: grain = товар x категория x бренд.

## JOIN cardinality

- Добавлена функция `check_merge_cardinality`.
- Добавлен тест на many-to-one violation.
- Документ `docs/schema.md` предупреждает о double counting revenue после JOIN session-level к event-level таблицам.

## Ordered funnel

- Добавлен SQL `sql/metrics/01_ordered_funnel_session.sql`.
- Добавлена функция `calculate_ordered_funnel`.
- Добавлен тест, который отличает ordered funnel от unordered funnel.

## Retention

- Retention denominator описан в `docs/metric_dictionary.md`.
- Добавлена функция `calculate_retention_denominator`.
- Добавлен тест на unique users в cohort denominator.

## Sessionization

- Добавлен документ `docs/sessionization.md`.
- В тестах проверена граница 30 минут:
  - ровно 30 минут остается в той же сессии;
  - больше 30 минут создает новую сессию.

## Data leakage

- В modeling добавлена проверка `validate_no_target_leakage`.
- Запрещены очевидные target-derived признаки: `purchase_flag`, `purchases_cnt`, `revenue` и близкие поля.
- Документация фиксирует, что propensity model — это session-level scoring по уже наблюдаемому поведению, а не causal proof и не pre-session prediction.

## Тесты

Фактически выполнено:

```powershell
python -m pytest
python -m ruff check .
python scripts\verify_project.py
python scripts\build_project.py --skip-etl --skip-bi-export
```

Результат:

- pytest: 34 passed;
- ruff: all checks passed;
- build_project smoke: успешно пересобрал DuckDB marts без ETL и BI export.

## Dashboard

- Dashboard screenshot сохранен в `docs/images/dashboard_overview.png`.
- DataLens setup guide существует.
- BI export использует aggregated propensity deciles вместо большого session-level файла.
- Dashboard нельзя создать автоматически, это явно описано.

## Зависимости

- `ruff` добавлен в `requirements.txt`.
- `pyproject.toml` содержит pytest и ruff configuration.
- `.env.example` добавлен, секреты не используются.

## Неиспользуемые или спорные файлы

- `main.py` пустой и может быть удален позже как Low priority cleanup.
- `assets/photo_2026-05-10_19-00-07.jpg` дублирует dashboard screenshot с неинформативным именем. Не удалялся, чтобы не потерять исходный screenshot.

## Лицензия

- Лицензия исходного dataset не утверждается в проекте как факт.
- В `docs/data_source.md` указано, что условия использования нужно проверять на странице Kaggle перед распространением данных.
- В репозитории нет отдельного `LICENSE` для кода проекта. Это Low priority, но перед публичным продвижением стоит выбрать лицензию.

## Остаточные ограничения

- Не выполнялся полный fresh install в новом venv из-за локального окружения и ранее известного риска Windows long path для `jupyter`.
- Не запускался полный `python scripts/build_project.py` с ETL, чтобы не трогать raw CSV и не пересобирать все тяжелые данные.
- Не запускалось повторное обучение модели в этом этапе, так как оно вторично и может быть долгим на 4,5 млн сессий.
- Не проверялась интерактивная сборка dashboard в Yandex DataLens.

## Итоговая оценка готовности

- ETL: готов.
- SQL: готов и структурирован.
- Data quality: улучшено, есть report и тесты.
- Funnel: есть unordered и ordered логика.
- Retention: методология описана и покрыта тестами.
- Metrics: добавлен словарь и функции ARPU/AOV/ARPPU.
- ML: оставлен вторичным, добавлен leakage guard.
- Dashboard: готов как ручной BI layer с инструкцией.
- README: усилен для интервью и портфолио.
