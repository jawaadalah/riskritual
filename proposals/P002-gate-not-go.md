# Lesson proposal P002: Losses concentrate in trades taken while the gate was not GO

Status: pending (a human must approve before anything changes)

## Evidence from the journal

- Pattern: trades with gate_state != GO
- Occurrences: 4 trades
- Win rate on those trades: 0.0%
- Expectancy on those trades: -0.975 R
- Total cost of the pattern: -3.9 R

The pattern repeated at least 3 times and cost at least
1.0 R in total, so the learning loop proposes a rule.

## Proposed checklist change

Add rule `no_entry_unless_go`:

> No new entry while the circuit breaker is HOLD or STOP; wait for a GO state, however good the setup looks.

## How to apply

Review the evidence. If you agree, run:

```bash
python3 riskritual.py approve-proposal P002
```

Nothing changes until that command runs. Educational only - not financial advice.

```json
{
  "proposal_id": "P002",
  "pattern": "gate-not-go",
  "status": "pending",
  "action": "add_rule",
  "rule_key": "no_entry_unless_go",
  "rule_text": "No new entry while the circuit breaker is HOLD or STOP; wait for a GO state, however good the setup looks.",
  "evidence": {
    "evidence_label": "trades with gate_state != GO",
    "trades": 4,
    "win_rate_pct": 0.0,
    "expectancy_r": -0.975,
    "total_r": -3.9
  }
}
```
