-- Each ordered funnel step is a subset of the previous one:
-- cart sessions <= view sessions, purchase sessions <= cart sessions.
select session_date, step, sessions_cnt, previous_step_sessions_cnt
from {{ ref('mart_ordered_funnel_daily') }}
where sessions_cnt > previous_step_sessions_cnt
