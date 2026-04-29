from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd


def build_factor_tables(db_path: Path, sentiment_path: Path, returns_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(db_path)) as con:
        con.execute(
            """
            CREATE OR REPLACE TABLE sentiment AS
            SELECT
                ticker,
                CAST(call_date AS TIMESTAMP) AS call_date,
                fiscal_quarter,
                doc_sentiment,
                embedding_sentiment,
                sentiment_score,
                num_segments
            FROM read_parquet(?)
            """,
            [str(sentiment_path)],
        )

        con.execute(
            """
            CREATE OR REPLACE TABLE returns AS
            SELECT
                ticker,
                CAST(date AS TIMESTAMP) AS date,
                fwd_1m_return
            FROM read_parquet(?)
            """,
            [str(returns_path)],
        )

        con.execute(
            """
            CREATE OR REPLACE TABLE factor_panel AS
            SELECT
                s.ticker,
                DATE_TRUNC('day', s.call_date) AS signal_date,
                s.fiscal_quarter,
                s.sentiment_score,
                r.fwd_1m_return
            FROM sentiment s
            JOIN returns r
              ON s.ticker = r.ticker
             AND DATE_TRUNC('day', s.call_date) = DATE_TRUNC('day', r.date)
            """
        )


def compute_daily_ic(db_path: Path) -> pd.DataFrame:
    query = """
        SELECT
            signal_date,
            corr(sentiment_score, fwd_1m_return) AS ic,
            count(*) AS n_obs
        FROM factor_panel
        GROUP BY signal_date
        HAVING count(*) >= 5
        ORDER BY signal_date
    """
    with duckdb.connect(str(db_path)) as con:
        return con.execute(query).fetchdf()


def compute_summary_stats(db_path: Path) -> pd.DataFrame:
    query = """
        WITH daily AS (
            SELECT
                signal_date,
                corr(sentiment_score, fwd_1m_return) AS ic
            FROM factor_panel
            GROUP BY signal_date
            HAVING count(*) >= 5
        )
        SELECT
            avg(ic) AS mean_ic,
            stddev_pop(ic) AS vol_ic,
            avg(ic) / NULLIF(stddev_pop(ic), 0) AS ic_ir,
            count(*) AS n_days
        FROM daily
    """
    with duckdb.connect(str(db_path)) as con:
        return con.execute(query).fetchdf()
