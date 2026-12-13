# DSA Lakehouse Pipeline — Batch ELT over the EU Transparency Database

[![CI](https://github.com/USERNAME/dsa-lakehouse-pipeline/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml) ![Python](https://img.shields.io/badge/python-3.11-blue)

This project builds a production-style medallion pipeline for EU DSA Statements of Reasons: daily dumps are partitioned, validated and written as Parquet, transformed with dbt/DuckDB into a star schema, orchestrated with Dagster, and exposed through Evidence.

## Results

| Metric | Value |
|---|---|
| Local synthetic ingestion test | Implemented and verified by pytest |
| Live DSA rows/day | Not claimed until a live run is documented |
| Pipeline runtime | Not measured yet |
| Monthly cost | €0 with local/free-tier services |

## Architecture

```mermaid
flowchart LR
  DSA[DSA daily dump] --> ING[Python ingestion]
  ING --> BR[(Bronze Parquet)]
  BR --> SV[dbt silver]
  SV --> GD[dbt gold star schema]
  GD --> DQ[dbt quality gates]
  DQ --> EV[Evidence dashboard]
  ING --> RJ[Rejected Parquet]
```

## Quick start

```bash
python -m venv .venv
.venv/Scripts/pip install -e ".[dev,dbt,dagster]"
copy .env.example .env
make test
make lint
make up
```

The Dagster UI will be available at `http://localhost:3000`.

### Ingestion

```bash
dsa-ingest --date 2026-01-01
dsa-ingest --start 2026-01-01 --end 2026-01-07
MAX_ROWS=1000 SAMPLE_PLATFORMS="TikTok,YouTube" dsa-ingest --date 2026-01-01
```

## Data source

Raw daily data is downloaded from the official DSA Transparency Database:

- Download page: https://transparency.dsa.ec.europa.eu/explore-data/download
- Pre-processed global full Parquet ZIP pattern: `https://d3vax7phxnku8l.cloudfront.net/raw/pqt/data/tdb_data/global___full/daily_dumps_chunked/sor-global-YYYY-MM-DD-full.parquet.zip`

The exact URL and format rationale are documented in [docs/DECISIONS.md](docs/DECISIONS.md).

## Data model

- `fct_moderation_decision`
- `dim_platform`
- `dim_category`
- `dim_date`
- `agg_daily_platform_category`
- `agg_automation_rate`

## Key design decisions

- DuckDB over a distributed engine for the portfolio-scale local warehouse.
- Dagster partitions for explicit daily backfills and reruns.
- Hive-style `dt=YYYY-MM-DD/platform=global` partitioning for idempotent replacement.
- Parquet in both local and R2 storage with environment-selected backends.

## My role

Solo implementation: source discovery, ingestion, storage, dbt modelling, orchestration, dashboard, IaC, and CI.

## Limitations & next steps

- Live credentialed R2/Cloudflare resources are intentionally not created.
- Live daily volumes and runtime require a real data run.
- The Evidence project is scaffolded; data-specific SQL must be executed against a populated DuckDB warehouse.
- PySpark benchmarking is a stretch milestone.

## Data and licence

The DSA Transparency Database is licensed under CC BY 4.0. Source: European Commission. Pipeline code is MIT licensed.
