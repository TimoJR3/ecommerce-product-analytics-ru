-- GMV must be identical at event, session and daily KPI grain.
with event_gmv as (
    select sum(case when event_type = 'purchase' and price > 0 then price else 0 end) as gmv
    from {{ ref('fct_events') }}
),
session_gmv as (
    select sum(gmv) as gmv from {{ ref('fct_sessions') }}
),
daily_gmv as (
    select sum(gmv) as gmv from {{ ref('mart_kpi_daily') }}
)
select event_gmv.gmv as event_gmv, session_gmv.gmv as session_gmv, daily_gmv.gmv as daily_gmv
from event_gmv, session_gmv, daily_gmv
where abs(event_gmv.gmv - session_gmv.gmv) > 0.01
   or abs(event_gmv.gmv - daily_gmv.gmv) > 0.01
