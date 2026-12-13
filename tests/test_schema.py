import pyarrow as pa

from dsa_pipeline.schemas import validate_schema


def test_missing_required_columns_are_quarantined() -> None:
    table = pa.table({"uuid": ["a"]})

    valid, rejected = validate_schema(table)

    assert valid.num_rows == 0
    assert rejected.num_rows == 1
    assert "missing_required_columns" in rejected.column("reason")[0].as_py()
