from __future__ import annotations

import pyarrow as pa

REQUIRED_COLUMNS: dict[str, pa.DataType] = {
    "decision_visibility": pa.large_list(pa.string()),
    "decision_ground": pa.string(),
    "category": pa.string(),
    "territorial_scope": pa.large_list(pa.string()),
    "automated_detection": pa.string(),
    "automated_decision": pa.string(),
    "content_type": pa.large_list(pa.string()),
    "application_date": pa.string(),
    "created_at": pa.string(),
    "platform_name": pa.string(),
    "uuid": pa.string(),
}


def validate_schema(table: pa.Table) -> tuple[pa.Table, pa.Table]:
    missing = [name for name in REQUIRED_COLUMNS if name not in table.column_names]
    if missing:
        rows = table.to_pylist() if table.num_rows else [{}]
        return (
            table.slice(0, 0),
            pa.table(
                {
                    "reason": pa.array(
                        [f"missing_required_columns:{','.join(missing)}"] * len(rows)
                    ),
                    "raw": pa.array([str(row) for row in rows]),
                }
            ),
        )
    return table, pa.table(
        {
            "reason": pa.array([], type=pa.string()),
            "raw": pa.array([], type=pa.string()),
        }
    )
