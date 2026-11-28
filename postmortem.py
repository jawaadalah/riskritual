#!/usr/bin/env python3
"""The riskritual learning loop: journal -> evidence -> proposal -> approval.

postmortem.py reads a local trade journal and computes deterministic
statistics (win rate, expectancy, R-multiples, checklist compliance,
loss concentration per pattern). When a losing pattern repeats at
least MIN_REPEAT times with a materially negative total R, it writes a
lesson proposal into proposals/. A proposal is NEVER applied
automatically: a human must run the approve step, which only then
updates checklist.json and records the change in lessons-log.md.

    python3 postmortem.py                      # analyse + write proposals
    python3 riskritual.py approve-proposal P001
"""

import argparse
import csv
import json
import os
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))
DISCLAIMER = "Educational only - not financial advice."
MIN_REPEAT = 3
MIN_TOTAL_R = -1.0  # a pattern must also be materially costly, not just frequent

PATTERNS = [
    {
        "slug": "no-checklist",
        "title": "Losses concentrate in trades taken without the checklist",
        "match": lambda r: r["checklist_ok"] != "yes",
        "evidence_label": "trades with checklist_ok != yes",
        "rule_key": "checklist_completed",
        "rule_text": ("The pre-trade checklist must be fully completed and recorded "
                      "in the journal before entry; a trade without a completed "
                      "checklist is not taken."),
    },
    {
        "slug": "gate-not-go",
        "title": "Losses concentrate in trades taken while the gate was not GO",
        "match": lambda r: r["gate_state"] != "GO",
        "evidence_label": "trades with gate_state != GO",
        "rule_key": "no_entry_unless_go",
        "rule_text": ("No new entry while the circuit breaker is HOLD or STOP; "
                      "wait for a GO state, however good the setup looks."),
    },
]


def _stats(rows):
    n = len(rows)
    rs = [float(r["r_multiple"]) for r in rows]
    wins = [r for r in rs if r > 0]
    return {
        "trades": n,
        "win_rate_pct": round(100.0 * len(wins) / n, 4) if n else None,
        "expectancy_r": round(sum(rs) / n, 4) if n else None,
        "total_r": round(sum(rs), 4),
    }


def load_journal(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def analyse(rows):
    report = {"overall": _stats(rows), "patterns": [], "disclaimer": DISCLAIMER}
    for pat in PATTERNS:
        sel = [r for r in rows if pat["match"](r)]
        st = _stats(sel)
        qualifies = st["trades"] >= MIN_REPEAT and st["total_r"] <= MIN_TOTAL_R
        report["patterns"].append({
            "slug": pat["slug"], "title": pat["title"],
            "evidence_label": pat["evidence_label"], **st,
            "qualifies_for_proposal": qualifies,
        })
    return report


def next_proposal_id(proposals_dir):
    n = 1
    if os.path.isdir(proposals_dir):
        for fname in os.listdir(proposals_dir):
            if fname.startswith("P") and fname.endswith(".md"):
                try:
                    n = max(n, int(fname[1:4]) + 1)
                except ValueError:
                    pass
    return f"P{n:03d}"


def write_proposals(report, proposals_dir):
    os.makedirs(proposals_dir, exist_ok=True)
    created = []
    existing = set()
    if os.path.isdir(proposals_dir):
        for fname in os.listdir(proposals_dir):
            if fname.endswith(".md"):
                existing.add(fname)
    for pat in report["patterns"]:
        if not pat["qualifies_for_proposal"]:
            continue
        if any(pat["slug"] in f for f in existing):
            continue  # one open proposal per pattern is enough
        spec = next((p for p in PATTERNS if p["slug"] == pat["slug"]), None)
        pid = next_proposal_id(proposals_dir)
        block = {
            "proposal_id": pid, "pattern": pat["slug"], "status": "pending",
            "action": "add_rule", "rule_key": spec["rule_key"],
            "rule_text": spec["rule_text"],
            "evidence": {k: pat[k] for k in
                         ("evidence_label", "trades", "win_rate_pct",
                          "expectancy_r", "total_r")},
        }
        body = f"""# Lesson proposal {pid}: {pat['title']}

Status: pending (a human must approve before anything changes)

## Evidence from the journal

- Pattern: {pat['evidence_label']}
- Occurrences: {pat['trades']} trades
- Win rate on those trades: {pat['win_rate_pct']}%
- Expectancy on those trades: {pat['expectancy_r']} R
- Total cost of the pattern: {pat['total_r']} R

The pattern repeated at least {MIN_REPEAT} times and cost at least
{abs(MIN_TOTAL_R)} R in total, so the learning loop proposes a rule.

## Proposed checklist change

Add rule `{spec['rule_key']}`:

> {spec['rule_text']}

## How to apply

Review the evidence. If you agree, run:

```bash
python3 riskritual.py approve-proposal {pid}
```

Nothing changes until that command runs. {DISCLAIMER}

```json
{json.dumps(block, indent=2)}
```
"""
        path = os.path.join(proposals_dir, f"{pid}-{pat['slug']}.md")
        with open(path, "w") as f:
            f.write(body)
        created.append({"proposal_id": pid, "pattern": pat["slug"], "file": path})
    return created


def find_proposal(proposals_dir, pid):
    for fname in sorted(os.listdir(proposals_dir)):
        if fname.startswith(pid) and fname.endswith(".md"):
            return os.path.join(proposals_dir, fname)
    return None


def approve(pid, root=ROOT):
    proposals_dir = os.path.join(root, "proposals")
    path = find_proposal(proposals_dir, pid)
    if path is None:
        raise SystemExit(f"Proposal {pid} not found in {proposals_dir}")
    text = open(path).read()
    block = json.loads(text.split("```json", 1)[1].split("```", 1)[0])
    if block["status"] != "pending":
        raise SystemExit(f"Proposal {pid} is already {block['status']}; nothing to do.")
    checklist_path = os.path.join(root, "checklist.json")
    checklist = json.load(open(checklist_path))
    if any(r["key"] == block["rule_key"] for r in checklist["rules"]):
        raise SystemExit(f"Rule {block['rule_key']} already in checklist.json; "
                         "mark the proposal manually instead.")
    new_id = f"c{len(checklist['rules']) + 1}"
    checklist["rules"].append({"id": new_id, "key": block["rule_key"],
                               "text": block["rule_text"]})
    checklist["version"] += 1
    with open(checklist_path, "w") as f:
        json.dump(checklist, f, indent=2)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log_path = os.path.join(root, "lessons-log.md")
    entry = (f"\n## {now} - {pid} approved\n\n"
             f"- Pattern: {block['pattern']} ({block['evidence']['evidence_label']})\n"
             f"- Evidence: {block['evidence']['trades']} trades, "
             f"win rate {block['evidence']['win_rate_pct']}%, "
             f"expectancy {block['evidence']['expectancy_r']} R, "
             f"total {block['evidence']['total_r']} R\n"
             f"- Change: added checklist rule {new_id} `{block['rule_key']}`: "
             f"{block['rule_text']}\n")
    if not os.path.exists(log_path):
        with open(log_path, "w") as f:
            f.write("# Lessons log\n\nEvery approved lesson, with its evidence. "
                    "Proposals are never applied automatically.\n")
    with open(log_path, "a") as f:
        f.write(entry)
    block["status"] = "approved"
    new_text = text.replace('"status": "pending"', '"status": "approved"')
    new_text = new_text.replace("Status: pending", "Status: approved")
    with open(path, "w") as f:
        f.write(new_text)
    return {"proposal_id": pid, "rule_id": new_id, "rule_key": block["rule_key"],
            "checklist_version": checklist["version"], "approved_at": now}


def main():
    ap = argparse.ArgumentParser(description="Run the postmortem learning loop")
    ap.add_argument("--journal", default=os.path.join(ROOT, "journal.csv"))
    ap.add_argument("--proposals-dir", default=os.path.join(ROOT, "proposals"))
    args = ap.parse_args()
    rows = load_journal(args.journal)
    report = analyse(rows)
    created = write_proposals(report, args.proposals_dir)
    report["proposals_created"] = created
    report["disclaimer"] = DISCLAIMER
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
