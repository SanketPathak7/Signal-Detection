import pandas as pd

from earnings_factor.backtest import build_quantile_portfolio


def test_build_quantile_portfolio_outputs_spread() -> None:
    panel = pd.DataFrame(
        {
            "signal_date": pd.to_datetime(["2024-01-31"] * 10, utc=True),
            "ticker": [f"T{i}" for i in range(10)],
            "sentiment_score": list(range(10)),
            "fwd_1m_return": [x / 100 for x in range(10)],
        }
    )

    spread = build_quantile_portfolio(panel, n_quantiles=5)
    assert "ls_return" in spread.columns
    assert len(spread) == 1
    assert spread.iloc[0]["ls_return"] > 0
