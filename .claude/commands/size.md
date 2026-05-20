---
description: Size a position. Usage: /size SYM EQUITY RISK_PCT
---

Args: `$ARGUMENTS` = "SYM EQUITY RISK_PCT" (e.g. "AAPL 25000 0.005").

1. Parse the three arguments.
2. Run `python3 scripts/signals.py data/<SYM>.csv --equity <EQUITY> --risk <RISK_PCT>`.
3. If `data/<SYM>.csv` is missing, run `python3 scripts/fetch.py --symbol <SYM>` first.
4. Report: entry, stop distance, qty, risk in $, and the resulting
   notional exposure (qty * entry) as a % of equity. Warn if notional
   exposure exceeds 50% of equity.
