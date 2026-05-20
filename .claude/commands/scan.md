---
description: Refresh data and rank the watchlist for today's setups.
---

Run the full scan workflow:

1. Run `python3 scripts/fetch.py --watchlist watchlist.txt` to refresh data.
2. Run `python3 scripts/scan.py --watchlist watchlist.txt --equity 25000 --risk 0.005`.
3. Read the output and present the top 3 long ideas and top 3 short ideas
   in a compact table: symbol, score, entry, stop, target, qty, R:R.
4. Flag anything where ATR is unusually large vs the prior week — that's
   elevated risk and the qty math may be misleading.
5. Do NOT place orders. Just present the plan.
