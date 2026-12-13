# Architecture Decisions

## DSA download URL

**Decision:** Use the official pre-processed global full Parquet ZIP URL published in the dsa-tdb documentation.

**Pattern:** `https://d3vax7phxnku8l.cloudfront.net/raw/pqt/data/tdb_data/global___full/daily_dumps_chunked/sor-global-YYYY-MM-DD-full.parquet.zip`

**Evidence:** The official download page is https://transparency.dsa.ec.europa.eu/explore-data/download and the official dsa-tdb data-source documentation gives the CloudFront Parquet pattern for programmatic downloads.

**Trade-off:** The pre-processed bucket is documented as experimental and may lag raw dumps. The implementation can be pointed at local fixtures or a raw ZIP while preserving partition behavior.

## DuckDB over Spark

**Decision:** Use DuckDB for local and CI transformations.

**Why:** It is serverless, compact, fast for analytical scans, and sufficient for sampled portfolio datasets. Spark remains a stretch option for full-month benchmarking.

**Trade-off:** It is not the same distributed execution model as Spark, so this project does not claim unlimited-scale processing.

## Dagster over Airflow

**Decision:** Use Dagster assets and daily partitions.

**Why:** Partition-aware assets fit daily reprocessing and backfills, and Dagster's local UI is easy to run in Docker Compose.

**Trade-off:** Airflow is more common in managed enterprise deployments, but requires more infrastructure for this project.

## Partitioning scheme

**Decision:** Store bronze data at `lake/bronze/dt=YYYY-MM-DD/platform=global/data.parquet`.

**Why:** This is explicit, deterministic, and enables date/platform pruning. Rewriting the same partition makes reruns identical.

**Trade-off:** The initial implementation writes one global platform partition even if platform sampling is used.

## R2 storage

**Decision:** Keep R2 optional behind `STORAGE_BACKEND=r2` and use boto3-compatible S3 calls.

**Why:** This preserves a free, local development path and demonstrates a production object-storage switch.

**Trade-off:** Credentials and account configuration remain environment-managed and no cloud resource is provisioned without explicit user approval.
