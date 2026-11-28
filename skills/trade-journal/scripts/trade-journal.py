#!/usr/bin/env python3
import argparse, csv, json, sys
DISCLAIMER = "Educational only - not financial advice."
def r4(x):
    return None if x is None else round(float(x), 4)
def emit(obj):
    obj["disclaimer"] = DISCLAIMER
    print(json.dumps(obj, indent=2, sort_keys=True))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    a = ap.parse_args()
    with open(a.input) as f:
        rows = list(csv.DictReader(f))
    tickers = sorted({r["ticker"] for r in rows})
    dates = sorted(r["date"] for r in rows)
    total_r = sum(float(r["r_multiple"]) for r in rows)
    emit({"skill": "trade-journal", "trades": len(rows), "tickers": tickers,
          "date_from": dates[0] if dates else None,
          "date_to": dates[-1] if dates else None, "total_r": r4(total_r)})
if __name__ == "__main__":
    main()
