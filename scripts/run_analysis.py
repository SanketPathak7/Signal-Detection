from __future__ import annotations

import duckdb

from earnings_factor.backtest import build_quantile_portfolio
from earnings_factor.config import get_paths
from earnings_factor.duckdb_analysis import build_factor_tables, compute_daily_ic, compute_summary_stats


def main() -> None:
    paths = get_paths()

    sentiment_path = paths.features_dir / "sentiment_factor.parquet"
    returns_path = paths.market_dir / "forward_returns.parquet"

    build_factor_tables(paths.db_path, sentiment_path, returns_path)

    ic_daily = compute_daily_ic(paths.db_path)
    ic_summary = compute_summary_stats(paths.db_path)

    ic_daily.to_csv(paths.outputs_dir / "daily_ic.csv", index=False)
    ic_summary.to_csv(paths.outputs_dir / "ic_summary.csv", index=False)

    with duckdb.connect(str(paths.db_path)) as con:
        panel_df = con.execute("SELECT * FROM factor_panel ORDER BY signal_date, ticker").fetchdf()

    ls = build_quantile_portfolio(panel_df)
    ls.to_csv(paths.outputs_dir / "long_short_returns.csv", index=False)

    print("IC Summary:")
    print(ic_summary.to_string(index=False))
    print(f"Wrote outputs to {paths.outputs_dir}")


if __name__ == "__main__":
    main()
