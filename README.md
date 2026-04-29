# Earnings Call Sentiment Factor (NLP -> Investment Signal)

This project builds a quant research pipeline around earnings call transcripts and stores analysis-ready factor data in Parquet + DuckDB.

## Why this stack

- **DuckDB**: in-process analytical DB optimized for cross-sectional factor research.
- **Parquet**: columnar format for fast scans and interoperability with quant tooling.
- **Python NLP pipeline**: transcript scoring logic that can swap from mock embeddings to real LLM embeddings.

## Pipeline

1. Raw transcripts (`data/raw/transcripts.parquet`)
2. Sentiment scoring (lexicon + embedding proxy)
3. Factor features in Parquet (`data/features/sentiment_factor.parquet`)
4. Forward returns in Parquet (`data/market/forward_returns.parquet`)
5. DuckDB factor panel + daily IC
6. Quantile long-short backtest output (`outputs/long_short_returns.csv`)

## Project Structure

```text
src/earnings_factor/
  config.py
  data_io.py
  sentiment.py
  pipeline.py
  duckdb_analysis.py
  backtest.py
scripts/
  generate_mock_data.py
  run_pipeline.py
  run_analysis.py
tests/
sql/
```

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .

python scripts/generate_mock_data.py
python scripts/run_pipeline.py
python scripts/run_analysis.py
pytest -q
```

## Expected Outputs

- `outputs/factor.duckdb`
- `outputs/daily_ic.csv`
- `outputs/ic_summary.csv`
- `outputs/long_short_returns.csv`

## How to replace mock NLP with real LLM embeddings

1. Add your embedding provider call in `src/earnings_factor/sentiment.py`.
2. Replace `build_mock_embedding` with real vectors.
3. Train or calibrate a sentiment head (regression/classification) using historical labels.
4. Re-run the pipeline and compare IC / long-short spread.
