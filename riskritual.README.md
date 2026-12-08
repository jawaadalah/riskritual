<div align="center">

<img src="assets/logo.png?v=1" width="280" alt="riskritual logo">

# riskritual

**A vendor-neutral trading-process skill pack for any AI agent: market-regime checks, deterministic risk gates, trade planning, and a journal that actually teaches you — via proposals a human approves.**

![version](https://img.shields.io/badge/version-1.0.0-0A1931?style=for-the-badge&labelColor=2563EB)
![python](https://img.shields.io/badge/python-3.9%2B-0A1931?style=for-the-badge&labelColor=2563EB)
![dependencies](https://img.shields.io/badge/dependencies-0-0A1931?style=for-the-badge&labelColor=2563EB)
![skills](https://img.shields.io/badge/skills-16%20verified-0A1931?style=for-the-badge&labelColor=2563EB)
![license](https://img.shields.io/badge/license-MIT-0A1931?style=for-the-badge&labelColor=2563EB)

</div>

> ## ⚠️ Disclaimer
>
> **riskritual is an educational, process-improvement toolkit. It is not
> financial advice, not an investment advisory service, not a signal
> service, and not a broker execution platform.** It contains no order
> placement code and never talks to a broker. Trading and investing
> involve risk, including loss of principal. Past patterns — including
> every number in this repository's fictional example data — do not
> guarantee future results. Every decision, position size and trade is
> your own responsibility.

## What this is

A pack of **16 agent skills** (open `SKILL.md` format — works with Claude
Code, Codex, Copilot, or any agent that reads skill folders) that turn
scattered market checks into a repeatable ritual:

- **Market Regime** — breadth, uptrend, exposure posture
- **Risk Gates** — drawdown circuit-breaker (GO / HOLD / STOP), pre-trade
  discipline gate, position sizer
- **Trade Planning** — breakout planner, VCP-lite swing screener
- **Dividend** — yield + payout-safety screener
- **Portfolio** — return correlation / concentration warnings
- **Trade Memory** — journal, postmortem statistics, weekly digest,
  checklist audit
- **Meta** — a deterministic navigator and a skill validator

US and Indonesian (IDX, `.JK`) tickers are treated identically. The core
path needs **no API key and no network**: local CSV/JSON files in,
deterministic JSON out, disclaimer attached to every report.

## Quickstart

```bash
git clone https://github.com/jawaadalah/riskritual.git
cd riskritual

python3 riskritual.py verify --write-index   # run every skill fixture, rebuild index.json
python3 riskritual.py list                   # browse the pack
python3 riskritual.py navigator --goal daily-check --data csv
python3 riskritual.py postmortem             # learning loop over the example journal
python3 riskritual.py install --target claude   # copy Verified skills to ~/.claude/skills
python3 selftest.py                          # full test suite
```

## The learning loop (the heart of the pack)

Most toolkits journal your trades and stop there. riskritual closes the
loop — with a human holding the pen:

1. **Journal** — every closed trade lands in `journal.csv`, including
   whether the checklist was followed and what the gate state was.
2. **Evidence** — `postmortem.py` computes deterministic statistics:
   win rate, expectancy and total R overall, plus loss concentration
   per pattern (trades without the checklist, trades taken while the
   gate was not GO).
3. **Proposal** — a losing pattern that repeats **≥ 3 times** and costs
   **≥ 1 R** in total becomes a written lesson proposal in
   `proposals/` with the exact numbers attached.
4. **Approval** — nothing changes on its own. Only when a human runs
   `riskritual.py approve-proposal P001` does `checklist.json` gain the
   new rule, stamped into `lessons-log.md` with its evidence.

Journal → evidence → proposal → approval → a better checklist. That is
the whole trick, and it is fully testable offline (see `DEMO.md`).

## Verified, not vibes

Every skill ships a fixture: a small input file and the exact expected
JSON output. `verify.py` runs all of them and **generates** the
canonical `index.json` from the results — a skill is labelled
**Verified** only because its fixture just passed, never because
someone typed the label. Tiers: `Verified` (fixture passes) /
`Documented` (docs only) / `Failed` (fixture disagrees — CI-red).

## Workflows

Machine-readable manifests in `workflows/` chain skills with explicit
decision gates:

| Workflow | Goal | Gate |
|---|---|---|
| `daily-market-check` | 15-minute daily regime check, no API key | circuit-breaker STOP halts; HOLD caps posture |
| `weekly-portfolio-review` | journal, correlation, dividends, digest | — |
| `trade-memory-loop` | learn from closed trades | proposals need human approval |

The **navigator** (`navigator.py`) maps a goal + your data situation to
one workflow, deterministically — same input, same recommendation.

## How it compares

| | claude-trading-skills | riskritual |
|---|---|---|
| Agent support | Claude only (vendor-locked) | **Vendor-neutral** open SKILL.md format + installer for claude / codex / copilot / generic |
| Skill quality proof | Schema validation, manual audits | **Per-skill Verified tier from runnable fixtures**, index generated from evidence |
| Postmortem | Framework / templates | **Learning loop**: measured loss patterns → written proposals → human-approved checklist changes |
| Markets | US only | **US + IDX (`.JK`)** treated the same |
| Install | Manual per-skill upload | **One command** (`install --target …`) |
| Core data path | Some skills need paid APIs | **Local files only**, no API key, stdlib indicators included |
| Size | Large multi-tool repo | One small repo, 0 dependencies |

## Architecture

```
riskritual.py     CLI: list / verify / navigator / postmortem / approve-proposal / install
verify.py         fixture runner -> generates index.json (canonical, evidence-based)
navigator.py      deterministic goal -> workflow recommender
postmortem.py     learning-loop engine (journal stats -> proposals -> approvals)
indicators.py     SMA, EMA, RSI, MACD, ATR, Bollinger, correlation, drawdown (stdlib)
skills/<id>/      SKILL.md + scripts/<id>.py + fixtures/ (input, run.json, expected.json)
workflows/        JSON manifests: steps + decision gates + artifacts
data/             FICTIONAL example prices (AAPL, BBCA.JK, MSFT, TLKM.JK), dividends, equity curve
journal.csv       FICTIONAL example journal (14 trades, one deliberate losing pattern)
checklist.json    the living pre-trade checklist that approved lessons improve
proposals/        lesson proposals awaiting (or recording) human decisions
```

## Data formats

- Prices (single ticker): `date,open,high,low,close,volume`
- Prices (combined): `date,ticker,close`
- Journal: `id,date,ticker,pattern,entry,exit,qty,r_multiple,pnl,checklist_ok,gate_state`
- Dividends: `ticker,price,annual_dividend,payout_ratio,years_growing`

All example data in this repository is **fictional and generated** —
labelled as such wherever it appears — and exists so every skill and
the learning loop can be exercised end-to-end offline.

## License

MIT. See `LICENSE`.

---

*Educational only — not financial advice. Built as a process toolkit:
the ritual is the edge, if there is one.*
