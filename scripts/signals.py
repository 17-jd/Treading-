#!/usr/bin/env python3
"""Turn an indicator snapshot into a trade plan.

Rules (long):
  - close > SMA20 > SMA50  (uptrend)
  - 40 < RSI(14) < 70      (room to run, not overbought)
  - MACD histogram > 0     (momentum confirming)
  - close >= VWAP20        (above value)

Rules (short) mirror the above.

Position sizing: fixed-fractional. Risk = equity * risk_pct.
Stop = 1.5 * ATR(14). Qty = floor(risk_$ / stop_distance).
Target = entry +/- 2 * stop_distance (2R).
"""
from __future__ import annotations

import argparse
import math
import pathlib
from dataclasses import asdict, dataclass

from indicators import snapshot

STOP_ATR_MULT = 1.5
RR_TARGET = 2.0


@dataclass
class Plan:
    symbol: str
    side: str  # "long", "short", or "flat"
    score: float
    entry: float
    stop: float
    target: float
    qty: int
    risk_dollars: float
    reasons: list[str]


def _none_safe(*xs) -> bool:
    return all(x is not None for x in xs)


def evaluate(snap: dict, equity: float, risk_pct: float) -> Plan:
    sym = snap["symbol"]
    c = snap["close"]
    sma20, sma50 = snap["sma20"], snap["sma50"]
    rsi14 = snap["rsi14"]
    hist = snap["macd_hist"]
    vwap = snap["vwap20"]
    atr14 = snap["atr14"]
    reasons: list[str] = []

    if not _none_safe(sma20, sma50, rsi14, hist, vwap, atr14) or atr14 <= 0:
        return Plan(sym, "flat", 0.0, c, c, c, 0, 0.0, ["insufficient data"])

    long_checks = {
        "close>SMA20": c > sma20,
        "SMA20>SMA50": sma20 > sma50,
        "40<RSI<70": 40 < rsi14 < 70,
        "MACDhist>0": hist > 0,
        "close>=VWAP": c >= vwap,
    }
    short_checks = {
        "close<SMA20": c < sma20,
        "SMA20<SMA50": sma20 < sma50,
        "30<RSI<60": 30 < rsi14 < 60,
        "MACDhist<0": hist < 0,
        "close<=VWAP": c <= vwap,
    }
    long_score = sum(long_checks.values()) / len(long_checks)
    short_score = sum(short_checks.values()) / len(short_checks)

    risk_dollars = equity * risk_pct
    stop_dist = STOP_ATR_MULT * atr14

    if long_score >= 0.8 and long_score >= short_score:
        entry = c
        stop = entry - stop_dist
        target = entry + RR_TARGET * stop_dist
        qty = int(math.floor(risk_dollars / stop_dist)) if stop_dist > 0 else 0
        reasons = [k for k, v in long_checks.items() if v]
        return Plan(sym, "long", long_score, entry, stop, target, qty, risk_dollars, reasons)
    if short_score >= 0.8:
        entry = c
        stop = entry + stop_dist
        target = entry - RR_TARGET * stop_dist
        qty = int(math.floor(risk_dollars / stop_dist)) if stop_dist > 0 else 0
        reasons = [k for k, v in short_checks.items() if v]
        return Plan(sym, "short", short_score, entry, stop, target, qty, risk_dollars, reasons)

    reasons = [
        f"long={long_score:.0%}",
        f"short={short_score:.0%}",
        "no setup meets 80% threshold",
    ]
    return Plan(sym, "flat", max(long_score, short_score), c, c, c, 0, risk_dollars, reasons)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=pathlib.Path)
    ap.add_argument("--equity", type=float, default=25_000.0)
    ap.add_argument("--risk", type=float, default=0.005, help="risk fraction per trade")
    args = ap.parse_args()

    snap = snapshot(args.csv)
    plan = evaluate(snap, args.equity, args.risk)
    import json
    print(json.dumps(asdict(plan), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
