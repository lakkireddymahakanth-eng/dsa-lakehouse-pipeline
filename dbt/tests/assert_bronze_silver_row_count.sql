with counts as (
    select
        (select count(distinct uuid) from {{ ref('bronze_sor') }}) as bronze_distinct_ids,
        (select count(*) from {{ ref('silver_sor') }}) as silver_count
)
select *
from counts
where bronze_distinct_ids != silver_count
