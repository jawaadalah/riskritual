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
    account, risk_pct = float(d["account"]), float(d["risk_pct"])
    entry, stop = float(d["entry"]), float(d["stop"])
    per_unit = abs(entry - stop)
    risk_amount = account * risk_pct / 100.0
    shares = int(risk_amount // per_unit) if per_unit > 0 else 0
    value = shares * entry
    emit({"skill": "position-sizer", "risk_amount": r4(risk_amount),
          "per_unit_risk": r4(per_unit), "shares": shares,
          "position_value": r4(value),
          "actual_risk_pct": r4(shares * per_unit / account * 100) if account else None})
if __name__ == "__main__":
    main()
