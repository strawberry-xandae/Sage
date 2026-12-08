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


def read_tabular(path: Path) -> list[tuple[str, list[str]]]:
    """Return (source label, chunks) for a CSV file, or for each sheet of an Excel file."""
    if path.suffix.lower() == ".csv":
        return [(path.name, df_to_chunks(pd.read_csv(path, dtype=str), path.name))]
    sheets = pd.read_excel(path, sheet_name=None, dtype=str)
    return [
        (f"{path.name}#{name}", df_to_chunks(df, f"{path.name}#{name}"))
        for name, df in sheets.items()
    ]