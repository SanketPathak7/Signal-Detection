from earnings_factor.sentiment import score_text_lexicon


def test_score_text_lexicon_positive_vs_negative() -> None:
    pos = "strong growth momentum and resilient demand"
    neg = "weak demand with margin pressure and risk"
    assert score_text_lexicon(pos) > score_text_lexicon(neg)
