from __future__ import annotations

import os
from pathlib import Path

import boto3
import pyarrow as pa
import pyarrow.parquet as pq


class LocalStorage:
    def __init__(self, root: str | Path = "lake") -> None:
        self.root = Path(root)

    def write_partition(self, partition: str, table: pa.Table) -> Path:
        path = self.root / "bronze" / partition
        path.mkdir(parents=True, exist_ok=True)
        output = path / "data.parquet"
        pq.write_table(table, output)
        return output

    def write_rejected(self, partition: str, table: pa.Table) -> Path | None:
        if table.num_rows == 0:
            return None
        path = self.root / "bronze" / "_rejected" / partition
        path.mkdir(parents=True, exist_ok=True)
        output = path / "rejected.parquet"
        pq.write_table(table, output)
        return output


class R2Storage:
    def __init__(self) -> None:
        self.bucket = os.environ["R2_BUCKET"]
        self.client = boto3.client(
            "s3",
            endpoint_url=os.environ["R2_ENDPOINT_URL"],
            aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
            aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"],
        )

    def write_partition(self, partition: str, table: pa.Table) -> str:
        import io

        buffer = io.BytesIO()
        pq.write_table(table, buffer)
        key = f"bronze/{partition}/data.parquet"
        self.client.put_object(Bucket=self.bucket, Key=key, Body=buffer.getvalue())
        return f"s3://{self.bucket}/{key}"

    def write_rejected(self, partition: str, table: pa.Table) -> str | None:
        if table.num_rows == 0:
            return None
        import io

        buffer = io.BytesIO()
        pq.write_table(table, buffer)
        key = f"bronze/_rejected/{partition}/rejected.parquet"
        self.client.put_object(Bucket=self.bucket, Key=key, Body=buffer.getvalue())
        return f"s3://{self.bucket}/{key}"


def get_storage() -> LocalStorage | R2Storage:
    backend = os.getenv("STORAGE_BACKEND", "local").lower()
    if backend == "r2":
        return R2Storage()
    return LocalStorage(os.getenv("LAKE_ROOT", "lake"))
