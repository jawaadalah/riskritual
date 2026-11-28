#!/usr/bin/env python3
"""Self-test for riskritual. Run: python3 selftest.py

Covers indicators vs hand-computed values, every skill fixture, index
consistency, navigator determinism, the GO/HOLD/STOP gate states, the
full learning loop (proposal -> human approval -> checklist change),
the installer, and the presence of the not-financial-advice disclaimer.
Mutating tests run in temporary directories; the repo is never touched.
"""

import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import indicators as ind
import navigator
import postmortem
import verify

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ok  {name}")
    else:
        FAIL += 1
        print(f"FAIL  {name}")


def approx(a, b, tol=1e-9):
    return a is not None and abs(a - b) <= tol


print("== indicators vs hand-computed values ==")
check("sma warm-up + values", ind.sma([1, 2, 3, 4], 2) == [None, 1.5, 2.5, 3.5])
check("ema seeds at first value", approx(ind.ema([10, 11], 3)[0], 10.0))
check("rsi of rising series is 100", approx(ind.rsi(list(range(1, 30)), 14)[-1], 100.0))
m, s, h = ind.macd([1, 2, 3, 4, 5])
check("macd shapes", len(m) == len(s) == len(h) == 5)
check("atr of flat series is the range",
      approx(ind.atr([10] * 20, [8] * 20, [9] * 20, 14)[-1], 2.0))
mid, up, lo = ind.bollinger([5.0] * 25, 20)
check("bollinger of flat series collapses", approx(mid[-1], 5.0) and approx(up[-1], 5.0))
check("correlation of identical series is 1",
      approx(ind.correlation([0.1, -0.2, 0.3], [0.1, -0.2, 0.3]), 1.0))
check("max_drawdown hand value", approx(ind.max_drawdown([100, 120, 90, 110]), 0.25))
check("current_drawdown hand value", approx(ind.current_drawdown([100, 120, 90]), 0.25))

print("== skill fixtures + index ==")
index = verify.build_index()
tiers = {s["id"]: s["tier"] for s in index["skills"]}
check("16 skills present", len(index["skills"]) == 16)
check("all skills Verified", all(t == "Verified" for t in tiers.values()))
on_disk = json.load(open(os.path.join(ROOT, "index.json")))
check("index.json on disk matches regenerated tiers",
      {s["id"]: s["tier"] for s in on_disk["skills"]} == tiers)
check("every index entry lists workflows or is navigator-only",
      all("workflows" in s for s in index["skills"]))

print("== navigator determinism ==")
r1 = navigator.recommend("daily-check", "csv")
r2 = navigator.recommend("daily-check", "csv")
check("same input -> same output", r1 == r2)
check("daily-check -> daily-market-check", r1["workflow"] == "daily-market-check")
check("all recommended steps Verified",
      all(st["tier"] == "Verified" for st in r1["steps"]))
check("unknown goal -> workflow None",
      navigator.recommend("fly-to-moon", "csv")["workflow"] is None)
check("learn goal -> trade-memory-loop",
      navigator.recommend("learn", "csv")["workflow"] == "trade-memory-loop")

print("== circuit breaker states ==")
CB = os.path.join(ROOT, "skills", "drawdown-circuit-breaker", "scripts",
                  "drawdown-circuit-breaker.py")


def breaker_state(equity):
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
        w = csv.writer(f)
        w.writerow(["date", "equity"])
        for i, v in enumerate(equity):
            w.writerow([f"2026-01-{i+1:02d}", v])
        path = f.name
    out = subprocess.run([sys.executable, CB, path], capture_output=True, text=True)
    os.unlink(path)
    return json.loads(out.stdout)["state"]


check("small drawdown -> GO", breaker_state([100, 102, 99]) == "GO")
check("7% drawdown -> HOLD", breaker_state([100, 110, 102.3]) == "HOLD")
check("12% drawdown -> STOP", breaker_state([100, 110, 96.8]) == "STOP")

print("== learning loop ==")
rows = postmortem.load_journal(os.path.join(ROOT, "journal.csv"))
report = postmortem.analyse(rows)
pats = {p["slug"]: p for p in report["patterns"]}
check("no-checklist pattern qualifies (5 trades, -5.2R)",
      pats["no-checklist"]["qualifies_for_proposal"]
      and pats["no-checklist"]["trades"] == 5
      and approx(pats["no-checklist"]["total_r"], -5.2))
check("gate-not-go pattern qualifies (4 trades, -3.9R)",
      pats["gate-not-go"]["qualifies_for_proposal"]
      and approx(pats["gate-not-go"]["total_r"], -3.9))
few = [dict(r) for r in rows[:2]]  # only 2 trades: nothing may qualify
check("pattern under 3 repeats never qualifies",
      not any(p["qualifies_for_proposal"] for p in postmortem.analyse(few)["patterns"]))

with tempfile.TemporaryDirectory() as tmp:
    for fname in ("postmortem.py", "journal.csv", "checklist.json"):
        shutil.copy(os.path.join(ROOT, fname), os.path.join(tmp, fname))
    os.makedirs(os.path.join(tmp, "proposals"))
    sys.path.insert(0, tmp)
    import importlib
    pm = importlib.import_module("postmortem")
    rep = pm.analyse(pm.load_journal(os.path.join(tmp, "journal.csv")))
    created = pm.write_proposals(rep, os.path.join(tmp, "proposals"))
    check("proposals written for both patterns", len(created) == 2)
    before = json.load(open(os.path.join(tmp, "checklist.json")))
    check("checklist unchanged before approval", before["version"] == 1
          and len(before["rules"]) == 4)
    result = pm.approve("P001", root=tmp)
    after = json.load(open(os.path.join(tmp, "checklist.json")))
    check("approval adds the rule + bumps version",
          after["version"] == 2 and len(after["rules"]) == 5
          and after["rules"][-1]["key"] == "checklist_completed")
    check("lessons log written", os.path.exists(os.path.join(tmp, "lessons-log.md")))
    try:
        pm.approve("P001", root=tmp)
        check("double approval refused", False)
    except SystemExit:
        check("double approval refused", True)
    sys.path.remove(tmp)

print("== installer ==")
with tempfile.TemporaryDirectory() as tmp:
    dest = os.path.join(tmp, "agent-skills")
    out = subprocess.run([sys.executable, os.path.join(ROOT, "riskritual.py"),
                          "install", "--target", "generic", "--dest", dest],
                         capture_output=True, text=True)
    manifest = json.load(open(os.path.join(dest, "installed-index.json")))
    check("installer copies all 16 Verified skills", len(manifest["skills"]) == 16)
    check("copied skill keeps SKILL.md + script + fixtures",
          os.path.exists(os.path.join(dest, "position-sizer", "SKILL.md"))
          and os.path.exists(os.path.join(dest, "position-sizer", "scripts", "position-sizer.py"))
          and os.path.exists(os.path.join(dest, "position-sizer", "fixtures", "expected.json")))
    check("installer prints disclaimer", "not financial advice" in out.stdout)

print("== disclaimer + hygiene ==")
sizer = os.path.join(ROOT, "skills", "position-sizer", "scripts", "position-sizer.py")
fx = os.path.join(ROOT, "skills", "position-sizer", "fixtures", "input.json")
out = subprocess.run([sys.executable, sizer, fx], capture_output=True, text=True)
check("skill report output carries the disclaimer",
      "not financial advice" in out.stdout)
check("postmortem report carries the disclaimer",
      report["disclaimer"].__contains__("not financial advice"))
check("README carries the disclaimer",
      "not financial advice" in open(os.path.join(ROOT, "README.md")).read())
forbidden = "evo" + "lv"
bad = []
for base, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d != ".git"]
    for fname in files:
        p = os.path.join(base, fname)
        try:
            if forbidden in open(p, encoding="utf-8", errors="ignore").read().lower():
                bad.append(p)
        except OSError:
            pass
check("no forbidden internal term anywhere in the repo", not bad)

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
