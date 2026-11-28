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
    ap.add_argument("--checklist", required=True)
    a = ap.parse_args()
    plan = json.load(open(a.input))
    rules = json.load(open(a.checklist))["rules"]
    checks, failed = [], []
    for rule in rules:
        ok = bool(plan.get(rule["key"]))
        checks.append({"id": rule["id"], "key": rule["key"], "pass": ok})
        if not ok:
            failed.append(rule["id"])
    emit({"skill": "pre-trade-discipline-gate", "ticker": plan.get("ticker"),
          "verdict": "GO" if not failed else "BLOCKED", "checks": checks,
          "failed": failed})
if __name__ == "__main__":
    main()
