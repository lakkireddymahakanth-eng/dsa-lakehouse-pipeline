from __future__ import annotations

import io
import logging
import os
import zipfile
from datetime import date
from pathlib import Path

import httpx
import pyarrow as pa
import pyarrow.parquet as pq

from .schemas import validate_schema
from .storage import get_storage

LOGGER = logging.getLogger(__name__)
PARQUET_ZIP_TEMPLATE = (
    "https://d3vax7phxnku8l.cloudfront.net/raw/pqt/"
    "data/tdb_data/global___full/daily_dumps_chunked/"
    "sor-global-{date}-full.parquet.zip"
)


def iter_dates(start: date, end: date):
    current = start
    while current <= end:
        yield current
        current = current.fromordinal(current.toordinal() + 1)


def download_daily(date_value: date, timeout: float = 120.0) -> bytes:
    url = PARQUET_ZIP_TEMPLATE.format(date=date_value.isoformat())
    response = httpx.get(url, follow_redirects=True, timeout=timeout)
    response.raise_for_status()
    return response.content


def read_parquet_zip(payload: bytes) -> pa.Table:
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        parquet_members = [name for name in archive.namelist() if name.lower().endswith(".parquet")]
        if not parquet_members:
            raise ValueError("download archive contains no Parquet files")
        tables = [pq.read_table(io.BytesIO(archive.read(name))) for name in parquet_members]
    if len(tables) == 1:
        return tables[0]
    return pa.concat_tables(tables)


def read_source(source: str | Path) -> pa.Table:
    path = Path(source)
    if path.suffix.lower() == ".zip":
        return read_parquet_zip(path.read_bytes())
    if path.suffix.lower() == ".parquet":
        return pq.read_table(path)
    return pq.read_table(path) if path.is_dir() else pa.table({})


def ingest_date(date_value: date, source: str | Path | None = None) -> dict[str, int | str]:
    table = (
        read_source(source) if source is not None else read_parquet_zip(download_daily(date_value))
    )
    valid, rejected = validate_schema(table)

    max_rows = os.getenv("MAX_ROWS")
    if max_rows:
        valid = valid.slice(0, int(max_rows))

    platforms = os.getenv("SAMPLE_PLATFORMS")
    if platforms and "platform_name" in valid.column_names:
        selected = {name.strip() for name in platforms.split(",") if name.strip()}
        if selected:
            column = valid.column("platform_name")
            mask = pa.array([value.as_py() in selected for value in column])
            valid = valid.filter(mask)

    partition = f"dt={date_value.isoformat()}/platform=global"
    storage = get_storage()
    storage.write_partition(partition, valid)
    storage.write_rejected(partition, rejected)
    LOGGER.info(
        "Wrote %d valid rows and %d rejected rows for %s",
        valid.num_rows,
        rejected.num_rows,
        date_value,
    )
    return {
        "date": date_value.isoformat(),
        "valid_rows": valid.num_rows,
        "rejected_rows": rejected.num_rows,
    }
