{{ config(materialized='table') }}

select
    s.decision_id,
    s.application_date as date_key,
    p.platform_key,
    c.category_key,
    s.decision_visibility,
    case
        when lower(s.automated_detection) in ('yes', 'true', '1') then true
        else false
    end as automated_detection,
    s.automated_decision,
    s.content_type,
    case
        when s.territorial_scope is null then 0
        else length(split(trim(cast(s.territorial_scope as varchar), '[]'), ','))
    end as territorial_scope_count,
    date_diff('day', s.application_date, cast(s.created_at as date)) as days_to_decision
from {{ ref('silver_sor') }} s
join {{ ref('dim_platform') }} p on p.platform_name = s.platform_name
join {{ ref('dim_category') }} c on c.category = s.category
