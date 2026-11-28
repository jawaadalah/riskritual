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
    n = len(rows)
    ok = [r for r in rows if r["checklist_ok"] == "yes"]
    by_gate = {}
    for r in rows:
        by_gate[r["gate_state"]] = by_gate.get(r["gate_state"], 0) + 1
    emit({"skill": "checklist-audit", "trades": n,
          "compliance_pct": r4(100.0 * len(ok) / n) if n else None,
          "trades_without_checklist": n - len(ok), "by_gate_state": by_gate})
if __name__ == "__main__":
    main()
