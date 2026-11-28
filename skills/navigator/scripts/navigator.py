#!/usr/bin/env python3
import argparse, csv, json, sys
DISCLAIMER = "Educational only - not financial advice."
def r4(x):
    return None if x is None else round(float(x), 4)
def emit(obj):
    obj["disclaimer"] = DISCLAIMER
    print(json.dumps(obj, indent=2, sort_keys=True))

WORKFLOWS = {
  "daily-check": {"workflow": "daily-market-check",
                  "skills": ["market-breadth", "uptrend-analyzer", "drawdown-circuit-breaker", "exposure-coach"],
                  "gates": ["drawdown-circuit-breaker"]},
  "portfolio-review": {"workflow": "weekly-portfolio-review",
                       "skills": ["trade-journal", "portfolio-correlation", "dividend-screener", "weekly-digest"],
                       "gates": []},
  "learn": {"workflow": "trade-memory-loop",
            "skills": ["trade-journal", "trade-postmortem", "checklist-audit"],
            "gates": ["human-approval-of-proposals"]},
  "plan-trade": {"workflow": "daily-market-check",
                 "skills": ["breakout-planner", "swing-screener", "position-sizer", "pre-trade-discipline-gate"],
                 "gates": ["pre-trade-discipline-gate", "drawdown-circuit-breaker"]},
}
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    a = ap.parse_args()
    d = json.load(open(a.input))
    goal = d.get("goal", "")
    rec = WORKFLOWS.get(goal)
    if rec is None:
        emit({"skill": "navigator", "goal": goal, "workflow": None,
              "known_goals": sorted(WORKFLOWS)})
        return
    emit({"skill": "navigator", "goal": goal, "data": d.get("data", "none"),
          "workflow": rec["workflow"], "skills": rec["skills"], "gates": rec["gates"]})
if __name__ == "__main__":
    main()
