---
name: trade-journal
description: Validates and summarises a local trade journal CSV: trade count, tickers, date range and total R. The journal is the product's memory - everything else reads from it.
area: Trade Memory
data_needs: csv
---

# Trade Journal

Validates and summarises a local trade journal CSV: trade count, tickers, date range and total R. The journal is the product's memory - everything else reads from it.

## How to run

```bash
python3 scripts/trade-journal.py <input> [options]
```

Input is a local file (CSV or JSON) — no network, no API key. Output is
JSON on stdout and always carries the disclaimer field. This skill never
places orders and never talks to a broker; it only analyses local files
to support a human decision process.

## Safety

Educational only - not financial advice. Past patterns in local example
data say nothing about future results.
