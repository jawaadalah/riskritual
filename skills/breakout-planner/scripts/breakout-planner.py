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
    ap.add_argument("--lookback", type=int, default=20)
    a = ap.parse_args()
    with open(a.input) as f:
        rows = list(csv.DictReader(f))
    highs = [float(r["high"]) for r in rows]
    lows = [float(r["low"]) for r in rows]
    closes = [float(r["close"]) for r in rows]
    prior_high = max(highs[:-1][-a.lookback:])
    last = closes[-1]
    breakout = last > prior_high
    swing_low = min(lows[-5:])
    entry = last
    stop = min(swing_low, prior_high) if breakout else swing_low
    risk = entry - stop
    plan = None
    if breakout and risk > 0:
        plan = {"entry": r4(entry), "stop": r4(stop), "target": r4(entry + 2 * risk),
                "risk_per_unit": r4(risk)}
    emit({"skill": "breakout-planner", "ticker": a.ticker, "last_close": r4(last),
          "prior_high": r4(prior_high), "breakout": breakout, "plan": plan})
if __name__ == "__main__":
    main()
