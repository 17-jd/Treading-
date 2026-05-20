---
description: Log a trade. Usage: /journal SYM side entry stop target qty
---

Args: `$ARGUMENTS` = "SYM side entry stop target qty".

1. Run `python3 scripts/journal.py <SYM> <side> <entry> <stop> <target> <qty>`.
2. Confirm the row was appended by tailing `journal.csv`.
3. Compute and report planned R: (target-entry)/(entry-stop) for longs,
   or (entry-target)/(stop-entry) for shorts.
