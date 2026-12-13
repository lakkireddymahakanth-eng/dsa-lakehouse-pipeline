{{ config(materialized='table', unique_key='decision_id') }}

with normalized as (
    select
        cast(uuid as varchar) as decision_id,
        cast(platform_name as varchar) as platform_name,
        upper(trim(cast(category as varchar))) as category,
        cast(decision_visibility as varchar) as decision_visibility,
        lower(trim(cast(automated_detection as varchar))) as automated_detection,
        cast(automated_decision as varchar) as automated_decision,
        cast(content_type as varchar) as content_type,
        cast(territorial_scope as varchar) as territorial_scope,
        try_cast(application_date as date) as application_date,
        try_cast(created_at as timestamp) as created_at
    from {{ ref('bronze_sor') }}
    where uuid is not null
),
deduplicated as (
    select *,
        row_number() over (partition by decision_id order by created_at desc) as rn
    from normalized
)
select
    decision_id,
    platform_name,
    category,
    decision_visibility,
    automated_detection,
    automated_decision,
    content_type,
    territorial_scope,
    application_date,
    created_at
from deduplicated
where rn = 1
