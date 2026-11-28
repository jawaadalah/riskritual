---
name: weekly-digest
description: Summarises the last N days of a local journal: trades, win rate, net R, best and worst trade. A five-minute weekly review ritual.
area: Trade Memory
data_needs: csv
---

# Weekly Digest

Summarises the last N days of a local journal: trades, win rate, net R, best and worst trade. A five-minute weekly review ritual.

## How to run

```bash
python3 scripts/weekly-digest.py <input> [options]
```

Input is a local file (CSV or JSON) — no network, no API key. Output is
JSON on stdout and always carries the disclaimer field. This skill never
places orders and never talks to a broker; it only analyses local files
to support a human decision process.

## Safety

Educational only - not financial advice. Past patterns in local example
data say nothing about future results.
