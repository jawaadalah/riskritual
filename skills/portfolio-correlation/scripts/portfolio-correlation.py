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
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    a = ap.parse_args()
    series = {}
    with open(a.input) as f:
        for row in csv.DictReader(f):
            series.setdefault(row["ticker"], []).append(float(row["close"]))
    def rets(v):
        return [(v[i] - v[i-1]) / v[i-1] for i in range(1, len(v))]
    x, y = rets(series[a.a]), rets(series[a.b])
    n = min(len(x), len(y))
    x, y = x[:n], y[:n]
    mx, my = sum(x)/n, sum(y)/n
    cov = sum((i-mx)*(j-my) for i, j in zip(x, y))
    vx = sum((i-mx)**2 for i in x); vy = sum((j-my)**2 for j in y)
    corr = cov / (vx * vy) ** 0.5 if vx and vy else None
    emit({"skill": "portfolio-correlation", "a": a.a, "b": a.b, "points": n,
          "correlation": r4(corr),
          "concentration_warning": bool(corr is not None and corr > 0.8)})
if __name__ == "__main__":
    main()
