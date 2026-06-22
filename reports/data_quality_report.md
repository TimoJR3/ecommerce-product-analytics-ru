# Data quality report

Проверки выполнены на текущей локальной DuckDB-базе `data/marts/ecommerce.duckdb`.

| Check | Result |
|---|---:|
| events_cnt | 19 583 618 |
| missing_user_id | 0 |
| missing_event_time | 0 |
| unexpected_event_type | 0 |
| full_duplicates_after_cleaning | 0 |
| negative_price | 0 |
| purchase_without_product | 0 |
| purchase_without_user_or_session | 0 |
| events_without_source_session_id | 4 085 |
| sessions_cnt | 4 537 808 |
| sessions_without_start | 0 |
| negative_revenue_sessions | 0 |

## Интерпретация

- ETL удалил полные дубли и отрицательные цены.
- В данных есть события без исходного `user_session`; для них применяется fallback sessionization.
- Плохие строки не должны удаляться молча в будущих расширениях проекта: их нужно считать и показывать в отчете качества.

## Ограничения отчета

- Проверки основаны на текущем локальном состоянии marts.
- Если исходные CSV изменятся, отчет нужно пересобрать.
- Проверка `event_id` является synthetic hash check, так как в исходных данных нет готового `event_id`.
