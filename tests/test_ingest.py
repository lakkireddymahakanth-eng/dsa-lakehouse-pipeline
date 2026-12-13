from datetime import date

import pyarrow as pa
import pyarrow.parquet as pq

from dsa_pipeline.ingest import ingest_date


def make_table() -> pa.Table:
    return pa.table(
        {
            "uuid": ["a", "b"],
            "decision_visibility": [["REMOVED"], ["DISABLED"]],
            "decision_ground": ["ILLEGAL", "INCOMPATIBLE"],
            "category": [
                "STATEMENT_CATEGORY_VIOLENCE",
                "STATEMENT_CATEGORY_SCAMS_AND_FRAUD",
            ],
            "territorial_scope": [["DE"], ["FR", "ES"]],
            "automated_detection": ["Yes", "No"],
            "automated_decision": ["AUTOMATED", "NOT_AUTOMATED"],
            "content_type": [["TEXT"], ["VIDEO"]],
            "application_date": ["2026-01-01", "2026-01-02"],
            "created_at": ["2026-01-01 10:00:00", "2026-01-01 11:00:00"],
            "platform_name": ["Platform A", "Platform B"],
        }
    )


def test_ingest_is_idempotent(tmp_path, monkeypatch) -> None:
    source = tmp_path / "source.parquet"
    pq.write_table(make_table(), source)
    monkeypatch.setenv("LAKE_ROOT", str(tmp_path / "lake"))
    monkeypatch.setenv("STORAGE_BACKEND", "local")

    first = ingest_date(date(2026, 1, 1), source)
    first_count = pq.read_table(
        tmp_path / "lake/bronze/dt=2026-01-01/platform=global/data.parquet"
    ).num_rows
    second = ingest_date(date(2026, 1, 1), source)
    second_count = pq.read_table(
        tmp_path / "lake/bronze/dt=2026-01-01/platform=global/data.parquet"
    ).num_rows

    assert first["valid_rows"] == second["valid_rows"] == 2
    assert first_count == second_count == 2


def test_platform_and_row_limits(tmp_path, monkeypatch) -> None:
    source = tmp_path / "source.parquet"
    pq.write_table(make_table(), source)
    monkeypatch.setenv("LAKE_ROOT", str(tmp_path / "lake"))
    monkeypatch.setenv("STORAGE_BACKEND", "local")
    monkeypatch.setenv("SAMPLE_PLATFORMS", "Platform A")
    monkeypatch.setenv("MAX_ROWS", "1")

    result = ingest_date(date(2026, 1, 2), source)

    assert result["valid_rows"] == 1
