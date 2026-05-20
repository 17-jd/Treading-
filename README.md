# Treading- — Day Trading from Claude Code CLI (no paid API)

A zero-cost day-trading workbench you drive from the Claude Code CLI. No
broker API, no paid market-data subscription, no Anthropic API key
required beyond what the CLI already uses.

## How it stays "no API"

- **Market data** is pulled from [Stooq](https://stooq.com) as plain CSV
  over HTTPS. Stooq does not require an API key or account. As a fallback
  the scripts can also read CSVs you paste into `data/`.
- **Execution** is intentionally *paper only*. The CLI tells you what to
  trade and how big; you place the order in your broker manually. This
  keeps the project free of brokerage API keys and the regulatory surface
  that comes with them.
- **Intelligence** comes from Claude Code itself: the slash commands in
  `.claude/commands/` are how you ask Claude to scan a watchlist, analyse
  a single ticker, size a position, or journal a trade. Claude reads the
  CSV/indicator output the Python scripts emit.

## Layout

```
scripts/
  fetch.py        # pull OHLCV from Stooq -> data/<symbol>.csv
  indicators.py   # SMA, EMA, RSI(14), MACD, ATR(14), VWAP
  signals.py     # per-symbol signal + entry/stop/target/size
  scan.py         # run signals over watchlist.txt and rank
  journal.py      # append a trade row to journal.csv
watchlist.txt     # one symbol per line (e.g. AAPL, MSFT, SPY)
data/             # cached CSVs (gitignored)
journal.csv       # your trade log
.claude/commands/ # slash commands: /scan /analyze /size /journal /plan
```

## Quick start

```bash
# 1. install deps (stdlib only — no pip needed)
python3 --version    # 3.9+

# 2. fetch data for your watchlist
python3 scripts/fetch.py --watchlist watchlist.txt

# 3. scan it
python3 scripts/scan.py --watchlist watchlist.txt --equity 25000 --risk 0.005

# 4. inside Claude Code CLI:
/scan
/analyze AAPL
/size AAPL 25000 0.005
/journal AAPL long 182.40 181.10 184.90 50
```

## Slash commands

- `/scan` — refresh data, rank watchlist, surface the best long & short
  setups for the day.
- `/analyze <SYM>` — fetch latest bars, dump indicators, and have Claude
  read them and write a one-paragraph trade thesis with entry, stop,
  target.
- `/size <SYM> <equity> <risk_pct>` — fixed-fractional position size off
  ATR(14) stop.
- `/journal <SYM> <side> <entry> <stop> <target> <qty>` — append the
  trade to `journal.csv`.
- `/plan` — Claude reads `journal.csv` + this morning's scan and drafts
  a daily trading plan (bias, focus list, max-loss budget).

## What this is NOT

- Not a broker. Nothing here places real orders.
- Not investment advice. The signals are mechanical rules; you are
  responsible for every trade you take.
- Not real-time. Stooq EOD data is delayed; intraday is best-effort.
  Treat this as a *swing/day setup scanner*, not a tick-by-tick bot.

## Risk rules baked in

- Per-trade risk default is **0.5% of equity** (fixed-fractional).
- Stop is **1.5 × ATR(14)** from entry by default.
- Reward:risk target is **2:1** unless overridden.
- `scan.py` refuses to emit a signal when ATR is undefined or volume is
  below a floor.

These are defaults, not gospel. Edit `scripts/signals.py` to taste.
