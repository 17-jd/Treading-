#!/usr/bin/env python3
"""Run signals over every CSV in data/ and rank the strongest setups."""
from __future__ import annotations

import argparse
import pathlib
import sys
from dataclasses import asdict

from indicators import snapshot
from signals import evaluate

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def read_watchlist(path: pathlib.Path) -> list[str]:
    syms: list[str] = []
    for line in path.read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            syms.append(line.upper())
    return syms


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--watchlist", type=pathlib.Path, default=ROOT / "watchlist.txt")
    ap.add_argument("--equity", type=float, default=25_000.0)
    ap.add_argument("--risk", type=float, default=0.005)
    args = ap.parse_args()

    if not DATA.exists():
        print("data/ is empty — run scripts/fetch.py first.", file=sys.stderr)
        return 1

    syms = read_watchlist(args.watchlist)
    plans = []
    for sym in syms:
        csv = DATA / f"{sym}.csv"
        if not csv.exists():
            print(f"  {sym:<8} (no csv, skipped)")
            continue
        try:
            snap = snapshot(csv)
        except ValueError as e:
            print(f"  {sym:<8} skipped: {e}")
            continue
        plans.append(evaluate(snap, args.equity, args.risk))

    longs = sorted([p for p in plans if p.side == "long"], key=lambda p: -p.score)
    shorts = sorted([p for p in plans if p.side == "short"], key=lambda p: -p.score)
    flats = [p for p in plans if p.side == "flat"]

    def fmt(p):
        return (
            f"  {p.symbol:<6} {p.side:<5} score={p.score:>5.0%}  "
            f"entry={p.entry:>8.2f} stop={p.stop:>8.2f} target={p.target:>8.2f} "
            f"qty={p.qty:>4d} risk=${p.risk_dollars:.2f}"
        )

    print(f"\n== LONG ({len(longs)}) ==")
    for p in longs:
        print(fmt(p))
    print(f"\n== SHORT ({len(shorts)}) ==")
    for p in shorts:
        print(fmt(p))
    print(f"\n== FLAT ({len(flats)}) ==  (no setup)")
    for p in flats:
        print(f"  {p.symbol:<6} {'; '.join(p.reasons)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
