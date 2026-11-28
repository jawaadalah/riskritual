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
    ap.add_argument("--ticker", default="UNKNOWN")
    ap.add_argument("--fast", type=int, default=50)
    ap.add_argument("--slow", type=int, default=200)
    a = ap.parse_args()
    with open(a.input) as f:
        closes = [float(r["close"]) for r in csv.DictReader(f)]
    f_, s_ = sma(closes, a.fast), sma(closes, a.slow)
    up = f_ is not None and s_ is not None and closes[-1] > f_ > s_
    score = sum([closes[-1] > (f_ or 1e18), (f_ or -1) > (s_ or 1e18), closes[-1] > (s_ or 1e18)])
    emit({"skill": "uptrend-analyzer", "ticker": a.ticker, "close": r4(closes[-1]),
          "sma_fast": r4(f_), "sma_slow": r4(s_), "uptrend": bool(up), "score": score})
if __name__ == "__main__":
    main()
