{{ config(materialized='table') }}

select distinct
    {{ dbt_utils.generate_surrogate_key(['platform_name']) }} as platform_key,
    platform_name
from {{ ref('silver_sor') }}
