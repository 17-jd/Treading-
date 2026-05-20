#!/usr/bin/env python3
"""Pure-stdlib OHLCV indicators. No pandas dependency.

Reads a Stooq-format CSV (Date,Open,High,Low,Close,Volume) and exposes
helpers for SMA, EMA, RSI(14), MACD(12,26,9), ATR(14), VWAP.
"""
from __future__ import annotations

import csv
import math
import pathlib
from dataclasses import dataclass


@dataclass
class Bar:
    date: str
    o: float
    h: float
    l: float
    c: float
    v: float


def load_csv(path: pathlib.Path) -> list[Bar]:
    bars: list[Bar] = []
    with path.open() as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            try:
                bars.append(
                    Bar(
                        date=row["Date"],
                        o=float(row["Open"]),
                        h=float(row["High"]),
                        l=float(row["Low"]),
                        c=float(row["Close"]),
                        v=float(row.get("Volume") or 0.0),
                    )
                )
            except (KeyError, ValueError):
                continue
    return bars


def sma(values: list[float], n: int) -> list[float | None]:
    out: list[float | None] = []
    s = 0.0
    for i, v in enumerate(values):
        s += v
        if i >= n:
            s -= values[i - n]
        out.append(s / n if i >= n - 1 else None)
    return out


def ema(values: list[float], n: int) -> list[float | None]:
    k = 2 / (n + 1)
    out: list[float | None] = []
    prev: float | None = None
    for i, v in enumerate(values):
        if i < n - 1:
            out.append(None)
            continue
        if prev is None:
            prev = sum(values[: n]) / n
            out.append(prev)
            continue
        prev = v * k + prev * (1 - k)
        out.append(prev)
    return out


def rsi(closes: list[float], n: int = 14) -> list[float | None]:
    out: list[float | None] = [None] * len(closes)
    if len(closes) <= n:
        return out
    gains = 0.0
    losses = 0.0
    for i in range(1, n + 1):
        d = closes[i] - closes[i - 1]
        gains += max(d, 0.0)
        losses += max(-d, 0.0)
    avg_g = gains / n
    avg_l = losses / n
    out[n] = 100 - 100 / (1 + (avg_g / avg_l if avg_l else math.inf))
    for i in range(n + 1, len(closes)):
        d = closes[i] - closes[i - 1]
        g = max(d, 0.0)
        l = max(-d, 0.0)
        avg_g = (avg_g * (n - 1) + g) / n
        avg_l = (avg_l * (n - 1) + l) / n
        out[i] = 100 - 100 / (1 + (avg_g / avg_l if avg_l else math.inf))
    return out


def macd(closes: list[float], fast: int = 12, slow: int = 26, sig: int = 9):
    ef = ema(closes, fast)
    es = ema(closes, slow)
    line = [
        (a - b) if (a is not None and b is not None) else None for a, b in zip(ef, es)
    ]
    valid = [x for x in line if x is not None]
    sig_tail = ema(valid, sig)
    signal: list[float | None] = [None] * (len(line) - len(sig_tail)) + sig_tail
    hist = [
        (a - b) if (a is not None and b is not None) else None
        for a, b in zip(line, signal)
    ]
    return line, signal, hist


def atr(bars: list[Bar], n: int = 14) -> list[float | None]:
    trs: list[float] = []
    for i, b in enumerate(bars):
        if i == 0:
            trs.append(b.h - b.l)
            continue
        pc = bars[i - 1].c
        trs.append(max(b.h - b.l, abs(b.h - pc), abs(b.l - pc)))
    out: list[float | None] = [None] * len(bars)
    if len(trs) < n:
        return out
    prev = sum(trs[:n]) / n
    out[n - 1] = prev
    for i in range(n, len(trs)):
        prev = (prev * (n - 1) + trs[i]) / n
        out[i] = prev
    return out


def vwap_session(bars: list[Bar]) -> float | None:
    """Rolling VWAP over the most recent ~20 bars as a proxy for daily VWAP
    when only EOD data is available."""
    if not bars:
        return None
    tail = bars[-20:]
    num = sum(((b.h + b.l + b.c) / 3) * b.v for b in tail)
    den = sum(b.v for b in tail)
    return num / den if den else None


def snapshot(path: pathlib.Path) -> dict:
    bars = load_csv(path)
    if len(bars) < 30:
        raise ValueError(f"not enough bars in {path.name} ({len(bars)})")
    closes = [b.c for b in bars]
    sma20 = sma(closes, 20)
    sma50 = sma(closes, 50)
    ema9 = ema(closes, 9)
    rsi14 = rsi(closes, 14)
    macd_line, macd_sig, macd_hist = macd(closes)
    atr14 = atr(bars, 14)
    last = bars[-1]
    return {
        "symbol": path.stem,
        "date": last.date,
        "close": last.c,
        "volume": last.v,
        "sma20": sma20[-1],
        "sma50": sma50[-1],
        "ema9": ema9[-1],
        "rsi14": rsi14[-1],
        "macd": macd_line[-1],
        "macd_signal": macd_sig[-1],
        "macd_hist": macd_hist[-1],
        "atr14": atr14[-1],
        "vwap20": vwap_session(bars),
        "bars": len(bars),
    }


if __name__ == "__main__":
    import argparse, json

    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=pathlib.Path)
    print(json.dumps(snapshot(ap.parse_args().csv), indent=2, default=str))
