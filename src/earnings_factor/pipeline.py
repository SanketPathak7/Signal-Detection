from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from earnings_factor.config import get_paths
from earnings_factor.data_io import load_prices, load_transcripts, write_parquet
from earnings_factor.sentiment import SentimentConfig, score_transcripts


@dataclass
class PipelineArtifacts:
    sentiment_path: Path
    prices_path: Path


def run_feature_pipeline(transcripts_path: Path, prices_path: Path) -> PipelineArtifacts:
    paths = get_paths()

    transcripts = load_transcripts(transcripts_path)
    prices = load_prices(prices_path)

    sentiment_df = score_transcripts(transcripts, config=SentimentConfig())

    sentiment_out = paths.features_dir / "sentiment_factor.parquet"
    prices_out = paths.market_dir / "forward_returns.parquet"

    write_parquet(sentiment_df, sentiment_out)
    write_parquet(prices, prices_out)

    return PipelineArtifacts(sentiment_path=sentiment_out, prices_path=prices_out)


def save_panel_csv(panel_df: pd.DataFrame, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    panel_df.to_csv(output_path, index=False)
