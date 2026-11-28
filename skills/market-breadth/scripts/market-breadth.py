#!/usr/bin/env python3
import argparse, csv, json, sys
DISCLAIMER = "Educational only - not financial advice."
def r4(x):
    return None if x is None else round(float(x), 4)
def emit(obj):
    obj["disclaimer"] = DISCLAIMER
    print(json.dumps(obj, indent=2, sort_keys=True))

def sma(vals, p):
    return sum(vals[-p:]) / p if len(vals) >= p else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--period", type=int, default=50)
    a = ap.parse_args()
    series = {}
    last_date = None
    with open(a.input) as f:
        for row in csv.DictReader(f):
            series.setdefault(row["ticker"], []).append(float(row["close"]))
            last_date = row["date"]
    per, above = {}, 0
    for t, closes in sorted(series.items()):
        m = sma(closes, a.period)
        ok = (m is not None and closes[-1] > m)
        per[t] = ok
        above += 1 if ok else 0
    n = len(series)
    emit({"skill": "market-breadth", "date": last_date, "tickers": n,
          "above_sma": above, "breadth_pct": r4(100.0 * above / n) if n else None,
          "period": a.period, "per_ticker": per})
if __name__ == "__main__":
    main()
