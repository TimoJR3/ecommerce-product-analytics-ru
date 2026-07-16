# Interview defense

## Рассказ на 30 секунд

Это портфолио-проект по продуктовой аналитике e-commerce event-data. Я построил ETL, DuckDB SQL-витрины, sessionization, funnel `view -> cart -> purchase`, cohort retention, segmentation, базовую модель purchase propensity и dashboard в Yandex DataLens. Главная ценность проекта — показать полный путь от сырых событий до воспроизводимых метрик и продуктовых гипотез.

## Рассказ на 2 минуты

Проект начинается с публичного Kaggle dataset про события e-commerce магазина косметики. Я не храню сырые данные в Git, а кладу их локально в `data/raw/`. ETL объединяет CSV, очищает типы, удаляет дубли, проверяет обязательные поля и сохраняет parquet. Затем DuckDB строит `fct_events`, `fct_sessions`, funnel marts, retention marts и product conversion marts. В ноутбуках и dashboard анализируются KPI, воронка, category/brand conversion, retention и segmentation. Модель purchase propensity используется вторично: не как causal proof и не как real-time воздействие до покупки, а как постсессионный scoring signal для аналитической диагностики.

## Рассказ на 10 минут

1. Показать README и business question.
2. Показать источник данных и ограничения.
3. Открыть `sql/staging/01_create_fct_events.sql` и объяснить grain события.
4. Открыть `sql/marts/02_create_fct_sessions.sql` и объяснить sessionization.
5. Открыть `sql/marts/03_create_mart_funnel_daily.sql` и explain funnel grain.
6. Открыть `sql/marts/04_create_mart_retention.sql` и explain denominator.
7. Показать dashboard screenshot.
8. Показать `docs/metric_dictionary.md`.
9. Показать model limitation в README или notebook.
10. Завершить гипотезами и experiment design.

## 30 сложных вопросов и ответы

1. Почему 30 минут для sessionization? Это стандартная эвристика web analytics, но не единственно правильная.
2. Что является grain `fct_events`? Одна строка — одно событие.
3. Что является grain `fct_sessions`? Одна строка — одна аналитическая сессия пользователя.
4. Почему нельзя считать LTV? Нет полного горизонта жизни пользователя и маржинальности.
5. Почему это не causal analysis? Нет randomized assignment и control/treatment.
6. Почему purchase event не равен заказу? В данных нет `order_id`.
7. Как считается GMV? `SUM(price)` для purchase с положительной ценой.
8. Где может быть double counting? При JOIN session-level GMV к event-level rows.
9. Чем ordered funnel отличается от unordered? Ordered требует последовательность событий во времени.
10. Есть ли begin_checkout? В данных нет, поэтому этап не добавляется искусственно.
11. Почему ML вторичен? Бизнес-ценность проекта в аналитике и гипотезах; ML — scoring appendix.
12. Где возможен leakage? В признаках, включающих purchase outcome или post-purchase данные.
13. Как это проверяется? `validate_no_target_leakage` и тесты.
14. Почему time split? Он ближе к будущему применению модели, чем random split.
15. Как проверяется retention denominator? Через cohort size и тесты.
16. Что делать с missing `user_session`? Восстанавливать по user-level timeout.
17. Что делать с одинаковыми timestamps? Использовать дополнительную сортировку, но признать ограничение.
18. Почему данные публичные, а не production? Источник Kaggle, нет внутреннего бизнес-контекста.
19. Какие KPI мониторить? Conversion, cart-to-purchase, cart drop-off, session-level долю сессий с корзиной без покупки, GMV, retention.
20. Какие сегменты важны? Categories/brands with traffic and weak conversion, first-time buyers, high-score sessions.
21. Почему dashboard важен? Он делает выводы доступными для бизнеса.
22. Что проверять перед интервью? Числа в README, dashboard и SQL.
23. Что слабое место проекта? Нет A/B results и полного business context.
24. Как улучшить? Добавить experiment design, больше features, отдельные screenshots.
25. Что такое ARPU? Revenue / active users.
26. Что такое средний чек? В источнике нет order_id, поэтому показан только proxy:
    GMV / purchase sessions.
27. Можно ли утверждать uplift? Нет.
28. Можно ли сравнивать бренды напрямую? Да, но с учетом traffic и mix effects.
29. Можно ли назвать пользователей churned? Только при явном временном окне.
30. Что сделано лично? Архитектура проекта, SQL, Python ETL, тесты, документы, dashboard packaging.

## Слабые места

- Нет данных о скидках, доставке, остатках и каналах трафика.
- Нет order_id.
- Нет реального эксперимента.
- Часть dashboard собирается вручную в Yandex DataLens.

## Роль инструментов разработки

В проекте использовались локальные инструменты разработки для аудита, рефакторинга документации, подготовки тестов и проверки воспроизводимости. Смысловые решения, ограничения и финальная проверка должны быть перепроверены владельцем проекта перед интервью.

## Как проверялся код

- `python -m pytest`
- `python -m ruff check .`
- smoke-проверки SQL и notebook JSON
- сверка README links

## Какие файлы открыть при демонстрации

1. `README.md`
2. `docs/metric_dictionary.md`
3. `sql/marts/03_create_mart_funnel_daily.sql`
4. `sql/marts/04_create_mart_retention.sql`
5. `bi/datalens/datalens_setup_guide.md`

## Какие числа перепроверить перед интервью

- GMV;
- purchase conversion rate;
- cart-to-purchase rate;
- event-level cart drop-off;
- session-level долю сессий с корзиной без покупки;
- cohort retention M1;
- top decile purchase rate.
