{{ config(materialized='table') }}

select distinct
    application_date as date_key,
    extract(year from application_date) as year,
    extract(month from application_date) as month,
    extract(day from application_date) as day
from {{ ref('silver_sor') }}
where application_date is not null
