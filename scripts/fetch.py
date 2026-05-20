#!/usr/bin/env python3
"""Download OHLCV CSVs from Stooq into data/.

Stooq exposes daily bars at:
    https://stooq.com/q/d/l/?s=<symbol>&i=d
US tickers must be suffixed with .us (e.g. aapl.us). No API key, no
account, no rate-limit headers — just CSV.
"""
from __future__ import annotations

import argparse
import os
import pathlib
import sys
import urllib.request
import urllib.error

STOOQ_URL = "https://stooq.com/q/d/l/?s={symbol}&i={interval}"
YAHOO_URL = (
    "https://query1.finance.yahoo.com/v7/finance/download/{symbol}"
    "?period1=0&period2=9999999999&interval=1d&events=history"
)
UA = "Mozilla/5.0 (treading-cli)"
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


def stooq_symbol(sym: str) -> str:
    sym = sym.strip().lower()
    if "." not in sym:
        sym = f"{sym}.us"
    return sym


def _http_get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _try_stooq(symbol: str, interval: str) -> str | None:
    try:
        body = _http_get(STOOQ_URL.format(symbol=stooq_symbol(symbol), interval=interval))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError):
        return None
    if not body.strip() or body.lstrip().lower().startswith(("<!doctype", "<html")):
        return None
    if not body.lstrip().lower().startswith("date,"):
        return None
    return body


def _try_yahoo(symbol: str) -> str | None:
    try:
        body = _http_get(YAHOO_URL.format(symbol=symbol.upper()))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError):
        return None
    if not body.lstrip().lower().startswith("date,"):
        return None
    # Yahoo includes an "Adj Close" column we drop to match Stooq schema.
    cleaned = []
    for i, line in enumerate(body.splitlines()):
        cols = line.split(",")
        if i == 0:
            cleaned.append("Date,Open,High,Low,Close,Volume")
            continue
        if len(cols) < 7:
            continue
        cleaned.append(",".join([cols[0], cols[1], cols[2], cols[3], cols[4], cols[6]]))
    return "\n".join(cleaned) + "\n"


def fetch_one(symbol: str, interval: str = "d") -> pathlib.Path:
    body = _try_stooq(symbol, interval)
    source = "stooq"
    if body is None:
        body = _try_yahoo(symbol)
        source = "yahoo"
    if body is None:
        raise RuntimeError(f"no free data source returned CSV for {symbol!r}")
    DATA_DIR.mkdir(exist_ok=True)
    out = DATA_DIR / f"{symbol.upper()}.csv"
    out.write_text(body)
    out.with_suffix(".source").write_text(source)
    return out


def read_watchlist(path: pathlib.Path) -> list[str]:
    syms = []
    for line in path.read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            syms.append(line)
    return syms


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--watchlist", type=pathlib.Path, default=ROOT / "watchlist.txt")
    ap.add_argument("--symbol", action="append", default=[])
    ap.add_argument("--interval", default="d", choices=["d", "w", "m"])
    args = ap.parse_args()

    symbols = list(args.symbol) or read_watchlist(args.watchlist)
    failures: list[tuple[str, str]] = []
    for sym in symbols:
        try:
            path = fetch_one(sym, args.interval)
            print(f"  {sym:<8} -> {path.relative_to(ROOT)}")
        except (urllib.error.URLError, RuntimeError) as e:
            failures.append((sym, str(e)))
            print(f"  {sym:<8} FAILED: {e}", file=sys.stderr)
    if failures:
        print(f"\n{len(failures)} symbol(s) failed.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
