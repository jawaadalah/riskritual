#!/usr/bin/env python3
"""riskritual — a vendor-neutral trading-process skill pack.

Subcommands:
    list             List skills from the generated index.json
    verify           Run every skill fixture; optionally regenerate index.json
    navigator        Recommend a workflow for a goal + data situation
    postmortem       Run the learning loop over journal.csv (writes proposals)
    approve-proposal Apply ONE pending lesson proposal to checklist.json
    install          Copy skills into another agent's skills directory

Everything is local files and the Python standard library. Nothing here
places orders, talks to a broker, or promises returns.

Educational only - not financial advice.
"""

import argparse
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
DISCLAIMER = "Educational only - not financial advice."

TARGET_HINTS = {
    "claude": "~/.claude/skills",
    "codex": "~/.codex/skills",
    "copilot": "~/.copilot/skills",
    "generic": "./agent-skills",
}


def load_index():
    path = os.path.join(ROOT, "index.json")
    if not os.path.exists(path):
        raise SystemExit("index.json missing - run: python3 riskritual.py verify --write-index")
    return json.load(open(path))


def cmd_list(args):
    index = load_index()
    for s in index["skills"]:
        if args.area and s["area"] != args.area:
            continue
        print(f"{s['id']:<28} {s['area']:<15} {s['tier']:<10} data:{s['data_needs']}")
    print("\nDisclaimer:", DISCLAIMER)
    return 0


def cmd_verify(args):
    import verify
    index = verify.build_index()
    counts = {}
    for s in index["skills"]:
        counts[s["tier"]] = counts.get(s["tier"], 0) + 1
        print(f"{s['tier']:>10}  {s['id']}  ({s['area']})")
    print(f"\nTotal: {len(index['skills'])} skills - " +
          ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())))
    if args.write_index:
        with open(os.path.join(ROOT, "index.json"), "w") as f:
            json.dump(index, f, indent=2)
        print("index.json written.")
    print("Disclaimer:", DISCLAIMER)
    return 1 if counts.get("Failed") else 0


def cmd_navigator(args):
    import navigator
    print(json.dumps(navigator.recommend(args.goal, args.data), indent=2, sort_keys=True))
    return 0


def cmd_postmortem(args):
    import postmortem
    rows = postmortem.load_journal(args.journal)
    report = postmortem.analyse(rows)
    created = postmortem.write_proposals(report, os.path.join(ROOT, "proposals"))
    report["proposals_created"] = created
    report["disclaimer"] = DISCLAIMER
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


def cmd_approve(args):
    import postmortem
    result = postmortem.approve(args.proposal_id)
    print(json.dumps(result, indent=2, sort_keys=True))
    print("Disclaimer:", DISCLAIMER)
    return 0


def cmd_install(args):
    index = load_index()
    by_id = {s["id"]: s for s in index["skills"]}
    if args.skill:
        wanted = args.skill
        unknown = [w for w in wanted if w not in by_id]
        if unknown:
            raise SystemExit(f"Unknown skill(s): {', '.join(unknown)}")
    elif args.all:
        wanted = [s["id"] for s in index["skills"]]
    else:
        wanted = [s["id"] for s in index["skills"] if s["tier"] == "Verified"]
    dest = os.path.expanduser(args.dest or TARGET_HINTS[args.target])
    os.makedirs(dest, exist_ok=True)
    installed = []
    for sid in wanted:
        src = os.path.join(ROOT, "skills", sid)
        dst = os.path.join(dest, sid)
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        installed.append({"id": sid, "tier": by_id[sid]["tier"], "area": by_id[sid]["area"]})
    manifest = {"installed_by": "riskritual", "target": args.target,
                "skills": installed, "disclaimer": DISCLAIMER}
    with open(os.path.join(dest, "installed-index.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"Installed {len(installed)} skill(s) for target '{args.target}' into {dest}")
    for s in installed:
        print(f"  - {s['id']} ({s['tier']})")
    print("Disclaimer:", DISCLAIMER)
    return 0


def main():
    ap = argparse.ArgumentParser(prog="riskritual", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("list")
    p.add_argument("--area")
    p.set_defaults(fn=cmd_list)

    p = sub.add_parser("verify")
    p.add_argument("--write-index", action="store_true")
    p.set_defaults(fn=cmd_verify)

    p = sub.add_parser("navigator")
    p.add_argument("--goal", required=True)
    p.add_argument("--data", default="none", choices=["none", "csv", "api"])
    p.set_defaults(fn=cmd_navigator)

    p = sub.add_parser("postmortem")
    p.add_argument("--journal", default=os.path.join(ROOT, "journal.csv"))
    p.set_defaults(fn=cmd_postmortem)

    p = sub.add_parser("approve-proposal")
    p.add_argument("proposal_id")
    p.set_defaults(fn=cmd_approve)

    p = sub.add_parser("install")
    p.add_argument("--target", required=True, choices=sorted(TARGET_HINTS))
    p.add_argument("--dest")
    p.add_argument("--skill", action="append", help="skill id (repeatable); default: Verified only")
    p.add_argument("--all", action="store_true", help="install every skill regardless of tier")
    p.set_defaults(fn=cmd_install)

    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
