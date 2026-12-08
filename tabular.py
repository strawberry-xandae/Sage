from __future__ import annotations

# tabular.py - turns CSV and Excel rows into text chunks (imported by ingest.py)
from pathlib import Path

import pandas as pd

ROWS_PER_CHUNK = 10


def df_to_chunks(df: pd.DataFrame, label: str) -> list[str]:
    """Write each row as 'column: value | column: value', 10 rows per chunk."""
    df = df.fillna("")
    lines = [
        " | ".join(f"{col}: {val}" for col, val in row.items() if str(val).strip())
        for _, row in df.iterrows()
    ]
    lines = [line for line in lines if line]          # skip fully empty rows
    return [
        f"[{label}]\n" + "\n".join(lines[i : i + ROWS_PER_CHUNK])
        for i in range(0, len(lines), ROWS_PER_CHUNK)
    ]


def read_csv_any(path: Path) -> pd.DataFrame:
    """CSVs saved by Excel on Windows are often cp1252, not UTF-8."""
    try:
        return pd.read_csv(path, dtype=str, encoding="utf-8-sig")
    except UnicodeDecodeError:
        return pd.read_csv(path, dtype=str, encoding="cp1252", encoding_errors="replace")


def read_tabular(path: Path, label: str | None = None) -> list[tuple[str, list[str]]]:
    """Return (source label, chunks) for a CSV file, or for each sheet of an Excel file."""
    label = label or path.name
    if path.suffix.lower() == ".csv":
        return [(label, df_to_chunks(read_csv_any(path), label))]
    sheets = pd.read_excel(path, sheet_name=None, dtype=str)
    return [
        (f"{label}#{name}", df_to_chunks(df, f"{label}#{name}"))
        for name, df in sheets.items()
    ]
