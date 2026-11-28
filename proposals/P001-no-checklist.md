# Lesson proposal P001: Losses concentrate in trades taken without the checklist

Status: pending (a human must approve before anything changes)

## Evidence from the journal

- Pattern: trades with checklist_ok != yes
- Occurrences: 5 trades
- Win rate on those trades: 0.0%
- Expectancy on those trades: -1.04 R
- Total cost of the pattern: -5.2 R

The pattern repeated at least 3 times and cost at least
1.0 R in total, so the learning loop proposes a rule.

## Proposed checklist change

Add rule `checklist_completed`:

> The pre-trade checklist must be fully completed and recorded in the journal before entry; a trade without a completed checklist is not taken.

## How to apply

Review the evidence. If you agree, run:

```bash
python3 riskritual.py approve-proposal P001
```

Nothing changes until that command runs. Educational only - not financial advice.

```json
{
  "proposal_id": "P001",
  "pattern": "no-checklist",
  "status": "pending",
  "action": "add_rule",
  "rule_key": "checklist_completed",
  "rule_text": "The pre-trade checklist must be fully completed and recorded in the journal before entry; a trade without a completed checklist is not taken.",
  "evidence": {
    "evidence_label": "trades with checklist_ok != yes",
    "trades": 5,
    "win_rate_pct": 0.0,
    "expectancy_r": -1.04,
    "total_r": -5.2
  }
}
```
