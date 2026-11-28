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
    ap.add_argument("--min-yield", type=float, default=2.0)
    ap.add_argument("--max-payout", type=float, default=0.8)
    ap.add_argument("--min-years", type=int, default=1)
    a = ap.parse_args()
    passed, rejected = [], []
    with open(a.input) as f:
        for row in csv.DictReader(f):
            y = float(row["annual_dividend"]) / float(row["price"]) * 100
            item = {"ticker": row["ticker"], "yield_pct": r4(y),
                    "payout_ratio": r4(row["payout_ratio"]),
                    "years_growing": int(row["years_growing"])}
            if y >= a.min_yield and float(row["payout_ratio"]) <= a.max_payout and int(row["years_growing"]) >= a.min_years:
                passed.append(item)
            else:
                rejected.append(item["ticker"])
    passed.sort(key=lambda x: -x["yield_pct"])
    emit({"skill": "dividend-screener", "passed": passed, "rejected": sorted(rejected)})
if __name__ == "__main__":
    main()
