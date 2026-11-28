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
    ap.add_argument("--ticker", default="UNKNOWN")
    a = ap.parse_args()
    with open(a.input) as f:
        rows = list(csv.DictReader(f))
    highs = [float(r["high"]) for r in rows]
    lows = [float(r["low"]) for r in rows]
    closes = [float(r["close"]) for r in rows]
    def rng(h, l):
        return (max(h) - min(l)) / (sum(h) / len(h)) * 100
    recent = rng(highs[-5:], lows[-5:])
    prior = rng(highs[-20:-5], lows[-20:-5])
    ratio = recent / prior if prior else None
    high20 = max(highs[-20:])
    near = (high20 - closes[-1]) / high20 * 100
    candidate = ratio is not None and ratio < 0.6 and near <= 5.0
    emit({"skill": "swing-screener", "ticker": a.ticker,
          "contraction_ratio": r4(ratio), "recent_range_pct": r4(recent),
          "prior_range_pct": r4(prior), "distance_to_high_pct": r4(near),
          "candidate": bool(candidate)})
if __name__ == "__main__":
    main()
