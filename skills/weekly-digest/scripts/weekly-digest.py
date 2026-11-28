#!/usr/bin/env python3
import argparse, csv, json, sys
DISCLAIMER = "Educational only - not financial advice."
def r4(x):
    return None if x is None else round(float(x), 4)
def emit(obj):
    obj["disclaimer"] = DISCLAIMER
    print(json.dumps(obj, indent=2, sort_keys=True))

from datetime import date, timedelta
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--end", required=True)
    ap.add_argument("--days", type=int, default=7)
    a = ap.parse_args()
    end = date.fromisoformat(a.end)
    start = end - timedelta(days=a.days - 1)
    with open(a.input) as f:
        rows = [r for r in csv.DictReader(f)
                if start <= date.fromisoformat(r["date"]) <= end]
    rs = [float(r["r_multiple"]) for r in rows]
    wins = [r for r in rs if r > 0]
    emit({"skill": "weekly-digest", "window": f"{start.isoformat()}..{end.isoformat()}",
          "trades": len(rows),
          "win_rate_pct": r4(100.0 * len(wins) / len(rs)) if rs else None,
          "net_r": r4(sum(rs)),
          "best_r": r4(max(rs)) if rs else None,
          "worst_r": r4(min(rs)) if rs else None})
if __name__ == "__main__":
    main()
