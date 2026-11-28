---
name: trade-postmortem
description: Deterministic journal statistics: win rate, expectancy in R, and the same numbers split by checklist compliance. The full proposal-generating engine lives in the root postmortem.py.
area: Trade Memory
data_needs: csv
---

# Trade Postmortem (stats)

Deterministic journal statistics: win rate, expectancy in R, and the same numbers split by checklist compliance. The full proposal-generating engine lives in the root postmortem.py.

## How to run

```bash
python3 scripts/trade-postmortem.py <input> [options]
```

Input is a local file (CSV or JSON) — no network, no API key. Output is
JSON on stdout and always carries the disclaimer field. This skill never
places orders and never talks to a broker; it only analyses local files
to support a human decision process.

## Safety

Educational only - not financial advice. Past patterns in local example
data say nothing about future results.
