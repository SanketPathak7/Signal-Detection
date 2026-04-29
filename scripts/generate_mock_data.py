from __future__ import annotations

from datetime import timedelta

import numpy as np
import pandas as pd

from earnings_factor.config import get_paths


def main() -> None:
    paths = get_paths()

    rng = np.random.default_rng(7)
    tickers = [f"TK{i:03d}" for i in range(1, 151)]
    call_dates = pd.date_range("2023-01-31", periods=12, freq="ME", tz="UTC")

    transcript_rows = []
    price_rows = []

    for d in call_dates:
        market_noise = rng.normal(0.0, 0.03)
        for t in tickers:
            latent_sent = rng.normal(0.0, 1.0)
            text = (
                "We see strong growth and resilient demand "
                if latent_sent > 0
                else "We see soft demand with margin pressure and risk"
            )
            transcript_rows.append(
                {
                    "ticker": t,
                    "call_date": d,
                    "fiscal_quarter": f"{d.year}Q{((d.month - 1) // 3) + 1}",
                    "speaker_role": "management",
                    "text": text,
                }
            )

            fwd = 0.01 + 0.02 * np.tanh(latent_sent / 2.0) + market_noise + rng.normal(0.0, 0.04)
            price_rows.append(
                {
                    "ticker": t,
                    "date": d,
                    "close": 100 + rng.normal(0.0, 8.0),
                    "next_month_date": d + timedelta(days=30),
                    "fwd_1m_return": fwd,
                }
            )

    transcripts_df = pd.DataFrame(transcript_rows)
    prices_df = pd.DataFrame(price_rows)

    transcripts_path = paths.raw_dir / "transcripts.parquet"
    prices_path = paths.raw_dir / "prices.parquet"

    transcripts_df.to_parquet(transcripts_path, index=False)
    prices_df.to_parquet(prices_path, index=False)

    print(f"Wrote transcripts to {transcripts_path}")
    print(f"Wrote prices to {prices_path}")


if __name__ == "__main__":
    main()
