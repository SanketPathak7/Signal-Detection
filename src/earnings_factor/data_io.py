from __future__ import annotations

from pathlib import Path
from typing import Iterable
import shutil

import pandas as pd


REQUIRED_TRANSCRIPT_COLUMNS = {
    "ticker",
    "call_date",
    "fiscal_quarter",
    "speaker_role",
    "text",
}


def load_transcripts(path: Path) -> pd.DataFrame:
    df = pd.read_parquet(path)
    missing = REQUIRED_TRANSCRIPT_COLUMNS - set(df.columns)
    if missing:
        missing_cols = ", ".join(sorted(missing))
        raise ValueError(f"Transcript file missing columns: {missing_cols}")
    df["call_date"] = pd.to_datetime(df["call_date"], utc=True)
    return df


def write_parquet(df: pd.DataFrame, path: Path, partition_cols: Iterable[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    partitions = list(partition_cols or [])
    if partitions:
        df.to_parquet(path, index=False, partition_cols=partitions)
        return

    if path.exists() and path.is_dir():
        shutil.rmtree(path)
    df.to_parquet(path, index=False)


def load_prices(path: Path) -> pd.DataFrame:
    df = pd.read_parquet(path)
    required = {"ticker", "date", "fwd_1m_return"}
    missing = required - set(df.columns)
    if missing:
        missing_cols = ", ".join(sorted(missing))
        raise ValueError(f"Prices file missing columns: {missing_cols}")
    df["date"] = pd.to_datetime(df["date"], utc=True)
    return df
