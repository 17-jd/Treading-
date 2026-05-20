#!/usr/bin/env python3
"""Append a trade row to journal.csv."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
JOURNAL = ROOT / "journal.csv"

COLUMNS = [
    "timestamp",
    "symbol",
    "side",
    "entry",
    "stop",
    "target",
    "qty",
    "status",
    "exit",
    "pnl",
    "notes",
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("symbol")
    ap.add_argument("side", choices=["long", "short"])
    ap.add_argument("entry", type=float)
    ap.add_argument("stop", type=float)
    ap.add_argument("target", type=float)
    ap.add_argument("qty", type=int)
    ap.add_argument("--status", default="open")
    ap.add_argument("--exit", dest="exit_", type=float, default=None)
    ap.add_argument("--pnl", type=float, default=None)
    ap.add_argument("--notes", default="")
    args = ap.parse_args()

    new_file = not JOURNAL.exists()
    with JOURNAL.open("a", newline="") as fh:
        w = csv.writer(fh)
        if new_file:
            w.writerow(COLUMNS)
        w.writerow(
            [
                dt.datetime.now().isoformat(timespec="seconds"),
                args.symbol.upper(),
                args.side,
                f"{args.entry:.4f}",
                f"{args.stop:.4f}",
                f"{args.target:.4f}",
                args.qty,
                args.status,
                f"{args.exit_:.4f}" if args.exit_ is not None else "",
                f"{args.pnl:.2f}" if args.pnl is not None else "",
                args.notes,
            ]
        )
    print(f"journaled: {args.symbol.upper()} {args.side} {args.qty}@{args.entry}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
