from __future__ import annotations

import subprocess

from dagster import DailyPartitionsDefinition, Definitions, asset

daily_partitions = DailyPartitionsDefinition(start_date="2026-01-01")


@asset(partitions_def=daily_partitions)
def dsa_bronze(context) -> str:
    date_value = context.partition_key
    subprocess.run(
        ["dsa-ingest", "--date", date_value],
        check=True,
    )
    return date_value


@asset(deps=[dsa_bronze], partitions_def=daily_partitions)
def dsa_silver_and_gold(context, dsa_bronze: str) -> str:
    subprocess.run(
        [
            "dbt",
            "build",
            "--project-dir",
            "dbt",
            "--profiles-dir",
            "dbt",
            "--select",
            "bronze_sor+",
        ],
        check=True,
    )
    return dsa_bronze


defs = Definitions(assets=[dsa_bronze, dsa_silver_and_gold])
