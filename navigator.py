#!/usr/bin/env python3
"""Deterministic goal-to-workflow navigator for riskritual.

Reads the generated index.json (skill tiers) and the workflow manifests
in workflows/, then recommends exactly one workflow for a stated goal
and data situation. No LLM, no network: the same input always produces
the same recommendation, which is what makes it testable.

    python3 navigator.py --goal daily-check --data csv
"""

import argparse
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
DISCLAIMER = "Educational only - not financial advice."

GOALS = {
    "daily-check": "daily-market-check",
    "plan-trade": "daily-market-check",
    "portfolio-review": "weekly-portfolio-review",
    "learn": "trade-memory-loop",
}


def recommend(goal, data, root=ROOT):
    index = json.load(open(os.path.join(root, "index.json")))
    tiers = {s["id"]: s["tier"] for s in index["skills"]}
    wf_id = GOALS.get(goal)
    if wf_id is None:
        return {"goal": goal, "workflow": None, "known_goals": sorted(GOALS),
                "disclaimer": DISCLAIMER}
    wf = json.load(open(os.path.join(root, "workflows", wf_id + ".json")))
    steps = [{"skill": st["skill"], "tier": tiers.get(st["skill"], "Missing"),
              "purpose": st["purpose"]} for st in wf["steps"]]
    data_ok = (wf["data_needs"] == "none" or data != "none")
    return {
        "goal": goal,
        "data": data,
        "workflow": wf["id"],
        "name": wf["name"],
        "data_needs": wf["data_needs"],
        "data_ok": data_ok,
        "steps": steps,
        "gates": wf.get("gates", []),
        "artifacts": wf.get("artifacts", []),
        "note": ("All recommended skills are usable with local files only."
                 if data_ok else
                 "This workflow needs local data files (csv/json). With data=none, "
                 "start with the trade-memory-loop on the example journal instead."),
        "disclaimer": DISCLAIMER,
    }


def main():
    ap = argparse.ArgumentParser(description="Recommend a riskritual workflow")
    ap.add_argument("--goal", required=True, help="one of: " + ", ".join(sorted(GOALS)))
    ap.add_argument("--data", default="none", choices=["none", "csv", "api"])
    args = ap.parse_args()
    print(json.dumps(recommend(args.goal, args.data), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
