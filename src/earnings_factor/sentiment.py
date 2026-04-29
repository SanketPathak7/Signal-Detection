from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


POSITIVE_WORDS = {
    "strong",
    "growth",
    "beat",
    "improve",
    "resilient",
    "efficient",
    "expanded",
    "momentum",
    "outperform",
    "optimistic",
}

NEGATIVE_WORDS = {
    "weak",
    "decline",
    "miss",
    "pressure",
    "uncertain",
    "headwind",
    "contract",
    "soft",
    "risk",
    "cautious",
}


@dataclass
class SentimentConfig:
    use_mock_embeddings: bool = True
    embedding_dim: int = 32


def _tokenize(text: str) -> list[str]:
    cleaned = "".join(ch.lower() if ch.isalnum() else " " for ch in text)
    return [tok for tok in cleaned.split() if tok]


def score_text_lexicon(text: str) -> float:
    tokens = _tokenize(text)
    if not tokens:
        return 0.0
    pos = sum(token in POSITIVE_WORDS for token in tokens)
    neg = sum(token in NEGATIVE_WORDS for token in tokens)
    return (pos - neg) / np.sqrt(len(tokens))


def build_mock_embedding(text: str, dim: int) -> np.ndarray:
    seed = abs(hash(text)) % (2**32 - 1)
    rng = np.random.default_rng(seed)
    v = rng.normal(0.0, 1.0, size=dim)
    norm = np.linalg.norm(v)
    return v if norm == 0 else v / norm


def score_transcripts(
    transcripts_df: pd.DataFrame,
    config: SentimentConfig | None = None,
) -> pd.DataFrame:
    cfg = config or SentimentConfig()
    df = transcripts_df.copy()

    df["text_sentiment"] = df["text"].astype(str).map(score_text_lexicon)

    if cfg.use_mock_embeddings:
        df["embedding"] = df["text"].astype(str).map(lambda t: build_mock_embedding(t, cfg.embedding_dim))
        df["embedding_sentiment"] = df["embedding"].map(lambda x: float(x[0]))
    else:
        # Placeholder for real embedding-based model output.
        df["embedding_sentiment"] = 0.0

    grouped = (
        df.groupby(["ticker", "call_date", "fiscal_quarter"], as_index=False)
        .agg(
            doc_sentiment=("text_sentiment", "mean"),
            embedding_sentiment=("embedding_sentiment", "mean"),
            num_segments=("text", "count"),
        )
        .sort_values(["call_date", "ticker"])
    )

    grouped["sentiment_score"] = 0.7 * grouped["doc_sentiment"] + 0.3 * grouped["embedding_sentiment"]
    return grouped
