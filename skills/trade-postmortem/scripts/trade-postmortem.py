#!/usr/bin/env python3
import argparse, csv, json, sys
DISCLAIMER = "Educational only - not financial advice."
def r4(x):
    return None if x is None else round(float(x), 4)
def emit(obj):
    obj["disclaimer"] = DISCLAIMER
    print(json.dumps(obj, indent=2, sort_keys=True))

def stats(rows):
    n = len(rows)
    wins = [r for r in rows if r > 0]
    return {"trades": n, "win_rate_pct": r4(100.0 * len(wins) / n) if n else None,
            "expectancy_r": r4(sum(rows) / n) if n else None}
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    a = ap.parse_args()
    with open(a.input) as f:
        rows = list(csv.DictReader(f))
    all_r = [float(r["r_multiple"]) for r in rows]
    by_chk = {}
    for key, sel in [("yes", lambda r: r["checklist_ok"] == "yes"),
                     ("no", lambda r: r["checklist_ok"] != "yes")]:
        by_chk[key] = stats([float(r["r_multiple"]) for r in rows if sel(r)])
    emit({"skill": "trade-postmortem", "overall": stats(all_r), "by_checklist": by_chk})
if __name__ == "__main__":
    main()
