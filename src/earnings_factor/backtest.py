from __future__ import annotations

import pandas as pd


def build_quantile_portfolio(panel_df: pd.DataFrame, n_quantiles: int = 5) -> pd.DataFrame:
    df = panel_df.copy().sort_values(["signal_date", "ticker"])
    df["q"] = df.groupby("signal_date")["sentiment_score"].transform(
        lambda s: pd.qcut(s.rank(method="first"), n_quantiles, labels=False, duplicates="drop") + 1
    )

    port = (
        df.groupby(["signal_date", "q"], as_index=False)
        .agg(avg_fwd_return=("fwd_1m_return", "mean"), n_names=("ticker", "count"))
        .sort_values(["signal_date", "q"])
    )

    long_leg = port[port["q"] == port["q"].max()][["signal_date", "avg_fwd_return"]].rename(
        columns={"avg_fwd_return": "long_return"}
    )
    short_leg = port[port["q"] == port["q"].min()][["signal_date", "avg_fwd_return"]].rename(
        columns={"avg_fwd_return": "short_return"}
    )

    spread = long_leg.merge(short_leg, on="signal_date", how="inner")
    spread["ls_return"] = spread["long_return"] - spread["short_return"]
    spread["cum_ls_return"] = (1.0 + spread["ls_return"]).cumprod() - 1.0
    return spread
