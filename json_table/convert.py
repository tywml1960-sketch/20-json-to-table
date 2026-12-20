"""Flatten JSON records into rows, then render a table.

The hard part is the shape: real JSON mixes nested objects, arrays and
missing keys. This flattens nested keys with dots, keeps the union of every
column, and fills the gaps with an empty cell.
"""

from __future__ import annotations

import csv
import io
import json
from typing import Any


def flatten(value: Any, prefix: str = "") -> dict[str, Any]:
    """Nested dict -> flat dict with dotted keys; lists become strings."""
    if isinstance(value, dict):
        flat: dict[str, Any] = {}
        for key, item in value.items():
            flat.update(flatten(item, f"{prefix}{key}."))
        return flat
    if isinstance(value, list):
        if all(not isinstance(item, (dict, list)) for item in value):
            return {prefix[:-1]: ", ".join(str(item) for item in value)}
        return {prefix[:-1]: json.dumps(value, ensure_ascii=False)}
    return {prefix[:-1] if prefix else "value": value}


def _records(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, dict):
        lists = [v for v in payload.values() if isinstance(v, list) and v and isinstance(v[0], dict)]
        payload = lists[0] if len(payload) == 1 and lists else [payload]
    if not isinstance(payload, list):
        raise ValueError("الـ JSON لازم يكون object أو list من objects")
    rows: list[dict[str, Any]] = []
    for item in payload:
        if not isinstance(item, dict):
            raise ValueError("كل عنصر في الـ list لازم يكون object")
        rows.append(flatten(item))
    return rows


def _columns(rows: list[dict[str, Any]]) -> list[str]:
    columns: list[str] = []
    for row in rows:
        for key in row:
            if key not in columns:
                columns.append(key)
    return columns


def to_markdown(payload: Any) -> str:
    rows = _records(payload)
    if not rows:
        return ""
    columns = _columns(rows)
    header = "| " + " | ".join(columns) + " |"
    divider = "| " + " | ".join("---" for _ in columns) + " |"
    body = [
        "| " + " | ".join(str(row.get(column, "")).replace("|", "\\|") for column in columns) + " |"
        for row in rows
    ]
    return "\n".join([header, divider, *body])


def to_csv(payload: Any) -> str:
    rows = _records(payload)
    if not rows:
        return ""
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=_columns(rows), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()
