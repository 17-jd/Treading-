---
description: Fetch and analyse a single ticker. Usage: /analyze SYM
---

The user passed `$ARGUMENTS` as the symbol (e.g. AAPL).

1. Run `python3 scripts/fetch.py --symbol $ARGUMENTS` to refresh.
2. Run `python3 scripts/indicators.py data/$ARGUMENTS.csv` and read the JSON.
3. Run `python3 scripts/signals.py data/$ARGUMENTS.csv --equity 25000 --risk 0.005`.
4. Write a 4-6 sentence trade thesis that covers:
   - trend (SMA20 vs SMA50, price vs both)
   - momentum (RSI, MACD histogram sign + magnitude)
   - value (close vs VWAP20)
   - volatility (ATR14 in dollars and as % of price)
   - the explicit entry / stop / target / qty from signals.py
5. End with one sentence on what would invalidate the thesis.
