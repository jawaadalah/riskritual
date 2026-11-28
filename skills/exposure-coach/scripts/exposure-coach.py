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
    d = json.load(open(a.input))
    breadth, dd = float(d["breadth_pct"]), float(d["drawdown_pct"])
    if dd >= 10:
        posture, cap = "NO_NEW_RISK", 0
        reason = "Drawdown at or above 10%: capital preservation comes first."
    elif dd >= 5 or breadth < 40:
        posture, cap = "REDUCE_ONLY", 40
        reason = "Weak breadth or elevated drawdown: only reduce exposure."
    elif breadth >= 60:
        posture, cap = "FULL", 80
        reason = "Broad participation: normal risk budget may be used."
    else:
        posture, cap = "CAUTIOUS", 60
        reason = "Mixed breadth: partial risk budget, extra confirmation required."
    emit({"skill": "exposure-coach", "posture": posture, "max_exposure_pct": cap,
          "reason": reason, "note": "Posture for human review - not an order."})
if __name__ == "__main__":
    main()
