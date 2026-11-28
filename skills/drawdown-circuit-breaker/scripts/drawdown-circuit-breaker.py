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
    ap.add_argument("--hold-at", type=float, default=5.0)
    ap.add_argument("--stop-at", type=float, default=10.0)
    a = ap.parse_args()
    with open(a.input) as f:
        eq = [float(r["equity"]) for r in csv.DictReader(f)]
    peak, cur_dd, max_dd = None, 0.0, 0.0
    for v in eq:
        peak = v if peak is None or v > peak else peak
        dd = (peak - v) / peak * 100 if peak else 0.0
        max_dd = max(max_dd, dd)
        cur_dd = dd
    if cur_dd >= a.stop_at:
        state, reason = "STOP", f"Current drawdown {cur_dd:.2f}% reached the {a.stop_at:.0f}% stop line."
    elif cur_dd >= a.hold_at:
        state, reason = "HOLD", f"Current drawdown {cur_dd:.2f}% is in the hold band ({a.hold_at:.0f}-{a.stop_at:.0f}%)."
    else:
        state, reason = "GO", f"Current drawdown {cur_dd:.2f}% is below the {a.hold_at:.0f}% hold line."
    emit({"skill": "drawdown-circuit-breaker", "state": state, "reason": reason,
          "current_drawdown_pct": r4(cur_dd), "max_drawdown_pct": r4(max_dd),
          "last_equity": r4(eq[-1])})
if __name__ == "__main__":
    main()
