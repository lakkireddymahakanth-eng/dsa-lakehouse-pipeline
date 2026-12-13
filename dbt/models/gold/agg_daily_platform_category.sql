{{ config(materialized='table') }}

select
    date_key,
    platform_key,
    category_key,
    count(*) as decision_count,
    avg(case when automated_detection then 1.0 else 0.0 end) as automation_rate
from {{ ref('fct_moderation_decision') }}
group by 1, 2, 3
