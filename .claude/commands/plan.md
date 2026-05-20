---
description: Draft today's trading plan from journal + fresh scan.
---

1. Read `journal.csv` (if it exists). Summarise: count of open trades,
   total open risk in $, last 5 closed trades' P&L.
2. Run the `/scan` workflow (fetch + scan) to get fresh setups.
3. Draft a one-page plan for the session:
   - market bias (use SPY and QQQ rows from the scan)
   - max daily loss budget (default: 3 × per-trade risk)
   - focus list: at most 3 longs and 2 shorts from the scan
   - one "no-trade" condition (e.g. "skip if SPY opens below its SMA20")
4. Do NOT place orders.
