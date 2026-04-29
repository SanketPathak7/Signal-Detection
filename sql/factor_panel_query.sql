SELECT
    s.ticker,
    DATE_TRUNC('day', s.call_date) AS signal_date,
    s.fiscal_quarter,
    s.sentiment_score,
    r.fwd_1m_return
FROM sentiment s
JOIN returns r
  ON s.ticker = r.ticker
 AND DATE_TRUNC('day', s.call_date) = DATE_TRUNC('day', r.date);
