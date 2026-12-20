# DSA Lakehouse Pipeline — Batch ELT over the EU Transparency Database

[![CI](https://github.com/USERNAME/dsa-lakehouse-pipeline/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml) ![Python](https://img.shields.io/badge/python-3.11-blue)

This project builds a production-style medallion pipeline for EU DSA Statements of Reasons: daily dumps are partitioned, validated and written as Parquet, transformed with dbt/DuckDB into a star schema, orchestrated with Dagster, and exposed through Evidence.

## Results

No real DSA backfill has been run and no daily-volume, rejection, dbt, runtime, idempotency,
or data-insight result is claimed. A HEAD request on 2026-12-20 to the documented 2026-12-19
official dump URL returned HTTP 200 and `Content-Length: 2691692130` (2,691,692,130 bytes,
about 2.51 GiB for one day). The current CLI buffers each whole archive before applying
`MAX_ROWS` / `SAMPLE_PLATFORMS`, so those options do not bound download memory or bandwidth.
The machine is an Intel Core i5-11400H @ 2.70 GHz with 12 logical processors and 16 GiB RAM.
Backfill is pending an owner decision about the large download or a streaming sampler.

The availability check on 2026-12-20 used:

```powershell
python -c "import httpx; u='https://d3vax7phxnku8l.cloudfront.net/raw/pqt/data/tdb_data/global___full/daily_dumps_chunked/sor-global-2026-12-19-full.parquet.zip'; r=httpx.head(u,follow_redirects=True,timeout=30); print(r.status_code,r.headers.get('content-length'),r.headers.get('content-type'))"
```

It returned `200 2691692130 application/zip`; no dump was downloaded.

| Required measurement | Result | Command / evidence |
|---|---|---|
| Rows, rejects, silver and gold counts | Not measured | Real backfill not run |
| Ingest, dbt build and dbt test runtime | Not measured | Real backfill not run |
| Parquet/raw size ratio and idempotency | Not measured | Real backfill not run |
| dbt test passed / failed / warned | Not measured | Real backfill not run |
| Insights and charts | Not available | No real gold layer exists |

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

## Limitations

- The local CLI currently buffers a complete daily archive before sampling; multi-gigabyte dumps need a streaming implementation or owner-approved resource plan.
- This project has no measured real-data volumes, runtime, quality results, or findings yet.
- Evidence is scaffolded and has not been built against a populated real-data warehouse.
- The current run is single-node; no PySpark benchmark is available.

## Data and licence

The DSA Transparency Database is licensed under CC BY 4.0. Source: European Commission. Pipeline code is MIT licensed.
