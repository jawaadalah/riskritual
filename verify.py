#!/usr/bin/env python3
"""Fixture verification and canonical index generation for riskritual.

Every skill that ships a script also ships a fixture (input + expected
output). This runner executes each fixture and compares the script's
JSON output with the expected file, exactly. A skill whose fixture
passes earns the tier "Verified"; a skill with documentation but no
passing fixture is "Documented"; a failing fixture is "Failed".

The canonical index.json is GENERATED from these results (never edited
by hand), so the published tier of a skill can never drift from the
evidence. Run:

    python3 verify.py                # report only
    python3 verify.py --write-index  # report + regenerate index.json
"""

import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DISCLAIMER = "Educational only - not financial advice."


def parse_frontmatter(path):
    meta = {}
    try:
        text = open(path).read()
    except OSError:
        return meta
    if text.startswith("---"):
        block = text.split("---", 2)[1]
        for line in block.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
    return meta


def run_fixture(skill_dir, sid):
    run_file = os.path.join(skill_dir, "fixtures", "run.json")
    exp_file = os.path.join(skill_dir, "fixtures", "expected.json")
    script = os.path.join(skill_dir, "scripts", sid + ".py")
    if not (os.path.exists(run_file) and os.path.exists(exp_file) and os.path.exists(script)):
        return None
    argv = json.load(open(run_file))["argv"]
    proc = subprocess.run([sys.executable, script] + argv,
                          cwd=skill_dir, capture_output=True, text=True)
    if proc.returncode != 0:
        return False
    try:
        got = json.loads(proc.stdout)
        want = json.load(open(exp_file))
    except json.JSONDecodeError:
        return False
    return got == want


def skill_workflows(root):
    """Map skill id -> sorted list of workflow ids that reference it."""
    mapping = {}
    wf_dir = os.path.join(root, "workflows")
    if os.path.isdir(wf_dir):
        for fname in sorted(os.listdir(wf_dir)):
            if not fname.endswith(".json"):
                continue
            wf = json.load(open(os.path.join(wf_dir, fname)))
            for step in wf.get("steps", []):
                mapping.setdefault(step["skill"], set()).add(wf["id"])
    return {k: sorted(v) for k, v in mapping.items()}


def build_index(root=ROOT):
    wf_map = skill_workflows(root)
    skills = []
    skills_dir = os.path.join(root, "skills")
    for sid in sorted(os.listdir(skills_dir)):
        sdir = os.path.join(skills_dir, sid)
        if not os.path.isdir(sdir):
            continue
        meta = parse_frontmatter(os.path.join(sdir, "SKILL.md"))
        result = run_fixture(sdir, sid)
        if result is True:
            tier = "Verified"
        elif result is False:
            tier = "Failed"
        else:
            tier = "Documented"
        skills.append({
            "id": sid,
            "area": meta.get("area", "Uncategorised"),
            "tier": tier,
            "data_needs": meta.get("data_needs", "none"),
            "description": meta.get("description", ""),
            "workflows": wf_map.get(sid, []),
        })
    skills.sort(key=lambda s: (s["area"], s["id"]))
    return {"version": 1, "generated_by": "verify.py", "skills": skills}


def main():
    ap = argparse.ArgumentParser(description="Verify skill fixtures and build index.json")
    ap.add_argument("--write-index", action="store_true")
    args = ap.parse_args()
    index = build_index()
    counts = {}
    for s in index["skills"]:
        counts[s["tier"]] = counts.get(s["tier"], 0) + 1
        print(f"{s['tier']:>10}  {s['id']}  ({s['area']})")
    print(f"\nTotal: {len(index['skills'])} skills - " +
          ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())))
    print("Disclaimer:", DISCLAIMER)
    if args.write_index:
        with open(os.path.join(ROOT, "index.json"), "w") as f:
            json.dump(index, f, indent=2)
        print("index.json written.")
    if counts.get("Failed"):
        sys.exit(1)


if __name__ == "__main__":
    main()
