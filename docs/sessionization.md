# Sessionization

Единственный источник логики — `sql/staging/02_create_stg_sessionized_events.sql`.
Downstream-код повторно не вычисляет сессии.

## Правила

1. Пустая строка `user_session` нормализуется в `NULL`.
2. Событие с непустым id сохраняет исходную сессию.
3. События без id рассматриваются отдельно от source-событий.
4. Внутри `user_id` missing-session события сортируются по времени и стабильным
   tie-break полям.
5. Новая derived-сессия начинается, если предыдущего missing-session события нет
   или inactivity gap строго больше 30 минут.
6. Ровно 30 минут остаются в той же сессии.
7. `session_key = user_id::session_origin::session_id`.

Добавление `user_id` защищает от редкого повторного использования одного исходного
session id разными пользователями. `session_origin` исключает collision source и
derived id.

## Проверенный результат

- distinct исходных `user_session`: 4 535 940;
- source session keys с учётом пользователя: 4 536 271;
- derived sessions: 1 539;
- все аналитические сессии: 4 537 810.

Старое значение 4 537 808 возникало из-за того, что `LAG` для пропущенных id
смотрел также на source-события, а cumulative counter рассчитывался по смешанному
потоку.
