-- Sessionization must not drop or duplicate events.
select
    (select count(*) from {{ ref('fct_events') }}) as events_cnt,
    (select count(*) from {{ ref('stg_sessionized_events') }}) as sessionized_cnt
where (select count(*) from {{ ref('fct_events') }})
   != (select count(*) from {{ ref('stg_sessionized_events') }})
