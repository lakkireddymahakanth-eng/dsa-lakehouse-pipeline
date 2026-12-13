# AGENTS.md — DSA Lakehouse Pipeline (P1, Data Engineering)

Also follow: `c:\Lakki_projects_VSCODE\portfolio-website\agent-kit\COMMON_RULES.md`

## Goal
A production-style **batch ELT pipeline** over the **EU Digital Services Act (DSA) Transparency Database**, the daily public dumps of platforms' content-moderation decisions ("statements of reasons"). It proves: orchestration, incremental idempotent loads, medallion modelling with dbt, data-quality gates, object storage, IaC, CI/CD and a public dashboard.

The author previously analysed this dataset in `c:\Lakki_projects_VSCODE\online safety project` (pandas only). This project industrialises it. Read that repo's `src/` and `Readme.md` for field meanings.

## Stack (do not swap without asking)
| Layer | Tool |
|---|---|
| Ingestion | Python (`httpx`, `polars` or `pyarrow`) |
| Storage | Parquet, partitioned `dt=YYYY-MM-DD/platform=…`. Local `./lake/` in dev; Cloudflare R2 (S3 API) in prod |
| Transform | dbt-core + dbt-duckdb (bronze → silver → gold) |
| Warehouse | DuckDB file (`warehouse.duckdb`); MotherDuck optional |
| Orchestration | Dagster (assets + daily partitions) for local/dev; GitHub Actions cron for scheduled prod runs |
| Data quality | dbt tests + `dbt-expectations`; a failed test must fail the run |
| IaC | Terraform (Cloudflare provider) for the R2 bucket |
| Dashboard | Evidence.dev static site → GitHub Pages |
| Packaging | Docker Compose (`make up` runs Dagster UI on :3000) |

## Architecture
```mermaid
flowchart LR
  DSA[DSA daily dumps] --> ING[ingest asset<br/>download, validate schema, write Parquet]
  ING --> BR[(bronze: raw Parquet)]
  BR --> SV[silver: typed, deduped, normalised enums]
  SV --> GD[gold: star schema]
  GD --> DQ{dbt tests}
  DQ -- pass --> EV[Evidence dashboard]
  DQ -- fail --> ALERT[fail run + GitHub issue]
```

## Data model (gold)
- `fct_moderation_decision` (grain: one statement of reason): decision_id, date_key, platform_key, category_key, decision_visibility, automated_detection (bool), automated_decision, content_type, territorial_scope_count, days_to_decision.
- `dim_platform`, `dim_category` (DSA statement category), `dim_date`.
- Aggregates: `agg_daily_platform_category`, `agg_automation_rate`.

## Hard requirements
1. **Idempotent:** re-running a partition replaces it; row counts are identical across reruns (covered by a test).
2. **Incremental:** `--start/--end` date range; a backfill of N days works.
3. **Sampling switch:** daily dumps can be several GB. `SAMPLE_PLATFORMS` / `MAX_ROWS` env vars keep CI and free tiers small. Defaults must run in GitHub Actions in < 20 min.
4. **Schema contract:** ingestion validates required columns and types and quarantines bad rows to `bronze/_rejected/`.
5. dbt docs (lineage graph) are generated and published with the dashboard.
6. Find the exact download URL format on https://transparency.dsa.ec.europa.eu/ (data download page). Don't guess it, and document it in `docs/DECISIONS.md`.

## Layout
```
src/dsa_pipeline/        ingest.py, schemas.py, storage.py (local|r2), cli.py
orchestration/           Dagster definitions (assets, partitions, schedules)
dbt/                     dbt project: models/{bronze,silver,gold}, tests, macros
dashboard/               Evidence.dev project
infra/terraform/         R2 bucket
tests/                   pytest (ingest, schema, idempotency)
.github/workflows/       ci.yml, daily.yml (cron), pages.yml
```
