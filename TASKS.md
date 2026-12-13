# TASKS — DSA Lakehouse Pipeline

## M0 Scaffold
- [x] `git init`, pyproject, ruff, pytest, Makefile, `.env.example`, `.gitignore` (lake/, *.duckdb, .env)
- [x] CI workflow: lint + tests
- **Accept:** `make lint test` passes locally and in CI.

## M1 Ingestion → bronze
- [x] Find and document the DSA daily dump URL format
- [x] `ingest --date 2026-01-01` downloads, streams/unzips, validates against `schemas.py`, writes Parquet to `lake/bronze/dt=…/`
- [x] Rejected rows go to `_rejected/` with a reason column
- [x] `MAX_ROWS` / `SAMPLE_PLATFORMS` limits
- **Accept:** running the same date twice gives identical row counts (pytest with a small fixture file).

## M2 dbt silver + gold
- [x] dbt-duckdb profile reading bronze Parquet via `read_parquet`
- [x] silver: typing, dedupe on decision id, enum normalisation
- [x] gold: star schema + aggregates from AGENTS.md
- [x] Tests: unique/not_null keys, accepted_values on enums, relationships, row-count-vs-bronze reconciliation
- **Accept:** `dbt build` green; a deliberately broken row makes it fail.

## M3 Orchestration
- [x] Dagster assets with daily partitions wrapping ingest + dbt (`dagster-dbt`)
- [ ] `docker compose up` → Dagster UI on :3000, and materialising one partition works
- [x] `.github/workflows/daily.yml`: cron runs yesterday's partition with sampling limits; on failure, opens a GitHub issue
- **Accept:** screenshot of a green Dagster run in `docs/`.

## M4 Cloud storage + IaC
- [x] `storage.py` backend switch `local|r2` (S3 API via `boto3`/`s3fs`)
- [x] Terraform for the R2 bucket; secrets only via env / GitHub secrets
- **Accept:** `terraform plan` output in `docs/`, and the pipeline runs against R2 when credentials are set. **Ask the user before creating any cloud resource.**

## M5 Dashboard
- [x] Evidence.dev pages: moderation volume over time, automation rate by platform, top categories, time-to-decision
- [x] `pages.yml` builds Evidence + dbt docs and deploys to GitHub Pages
- **Accept:** `npm run build` in `dashboard/` succeeds; README links to the live URL once the user has deployed it.

## M6 Polish
- [x] README with honest status, Mermaid diagram, and no fabricated metrics
- [x] `docs/DECISIONS.md` (DuckDB vs Spark, Dagster vs Airflow, partitioning scheme)
- [ ] Stretch: PySpark version of silver on one month + benchmark table vs DuckDB
