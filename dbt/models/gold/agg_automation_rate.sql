{{ config(materialized='table') }}

select
    platform_key,
    avg(case when automated_detection then 1.0 else 0.0 end) as automation_rate,
    count(*) as decision_count
from {{ ref('fct_moderation_decision') }}
group by 1
