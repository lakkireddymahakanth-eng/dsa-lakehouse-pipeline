{{ config(materialized='table') }}

select *
from read_parquet('{{ env_var("DSA_LAKE_ROOT", "lake") }}/bronze/dt=*/platform=*/data.parquet', union_by_name=true)
