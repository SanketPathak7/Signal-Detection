from __future__ import annotations

from earnings_factor.config import get_paths
from earnings_factor.pipeline import run_feature_pipeline


def main() -> None:
    paths = get_paths()
    transcripts_path = paths.raw_dir / "transcripts.parquet"
    prices_path = paths.raw_dir / "prices.parquet"

    artifacts = run_feature_pipeline(transcripts_path=transcripts_path, prices_path=prices_path)
    print(f"Sentiment factor saved to: {artifacts.sentiment_path}")
    print(f"Returns parquet saved to: {artifacts.prices_path}")


if __name__ == "__main__":
    main()
