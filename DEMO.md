# Demo — everything below was actually run

All data is the fictional example data committed in this repo.
Educational only — not financial advice.

## 1. Verify: every skill earns its tier

```bash
$ python3 riskritual.py verify --write-index
```

Result: **16 skills — Verified: 16** (dividend-screener, exposure-coach,
market-breadth, uptrend-analyzer, navigator, skill-validator,
portfolio-correlation, drawdown-circuit-breaker, position-sizer,
pre-trade-discipline-gate, checklist-audit, trade-journal,
trade-postmortem, weekly-digest, breakout-planner, swing-screener).
`index.json` was regenerated from those results.

## 2. Navigator: two scenarios

```bash
$ python3 riskritual.py navigator --goal daily-check --data csv
```
→ workflow `daily-market-check`, steps market-breadth → uptrend-analyzer
→ drawdown-circuit-breaker (gate) → exposure-coach, all tier Verified,
`data_ok: true`.

```bash
$ python3 riskritual.py navigator --goal learn --data none
```
→ workflow `trade-memory-loop`, `data_ok: false` with the note that the
example journal can be used to start; gate: proposals need human approval.

## 3. Workflow daily-market-check, end to end

Breadth over the fictional combined prices (SMA 50):

```json
{"breadth_pct": 25.0, "above_sma": 1, "tickers": 4,
 "per_ticker": {"AAPL": true, "BBCA.JK": false, "MSFT": false, "TLKM.JK": false}}
```

Uptrend for AAPL (fast 20 / slow 50): close 246.47 > SMA20 236.8215 >
SMA50 230.878 → `uptrend: true`, score 3.

Circuit breaker over the example equity curve:

```json
{"state": "STOP", "current_drawdown_pct": 12.3902,
 "reason": "Current drawdown 12.39% reached the 10% stop line."}
```

Exposure coach, fed breadth 50.0 and that 12.39% drawdown:

```json
{"posture": "NO_NEW_RISK", "max_exposure_pct": 0,
 "reason": "Drawdown at or above 10%: capital preservation comes first.",
 "note": "Posture for human review - not an order."}
```

The chain agrees with itself: weak breadth + a STOP gate = no new risk,
whatever the single uptrending ticker says.

## 4. Learning loop over the example journal

```bash
$ python3 riskritual.py postmortem
```

Overall (14 fictional trades): win rate 50.0%, expectancy +0.1286 R,
total +1.8 R. But two patterns qualify for proposals:

| Pattern | Trades | Win rate | Expectancy | Total |
|---|---|---|---|---|
| trades with checklist_ok != yes | 5 | 0.0% | −1.04 R | **−5.2 R** |
| trades with gate_state != GO | 4 | 0.0% | −0.975 R | **−3.9 R** |

Proposals written: `proposals/P001-no-checklist.md` and
`proposals/P002-gate-not-go.md` — both **pending**. The journal overall
is positive; the losses hide in exactly two process failures.

## 5. Human approval (run in a scratch copy for this demo)

```bash
$ python3 riskritual.py approve-proposal P001
{"proposal_id": "P001", "rule_id": "c5", "rule_key": "checklist_completed",
 "checklist_version": 2}
```

The checklist diff:

```diff
-  "version": 1,
+  "version": 2,
     ...
+    {
+      "id": "c5",
+      "key": "checklist_completed",
+      "text": "The pre-trade checklist must be fully completed and recorded in the journal before entry; a trade without a completed checklist is not taken."
+    }
```

`lessons-log.md` gained a stamped entry citing the evidence (5 trades,
0.0% win rate, −1.04 R expectancy, −5.2 R total). Running the same
approve command again is refused: "Proposal P001 is already approved;
nothing to do." In this repository itself, P001 and P002 are left
**pending** so you can run the approval yourself.

## 6. Self-test

```bash
$ python3 selftest.py
```

Covers hand-computed indicator values, all 16 fixtures, index
consistency, navigator determinism, GO/HOLD/STOP gate states, the full
learning loop (including "no approval → no change" and "double approval
refused"), the installer, and disclaimer presence. See the run output
in the release notes for the exact pass count.
