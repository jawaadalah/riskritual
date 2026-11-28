---
name: uptrend-analyzer
description: Classifies one ticker's trend from a local OHLCV CSV: close vs fast vs slow moving average, with a 0-3 participation score.
area: Market Regime
data_needs: csv
---

# Uptrend Analyzer

Classifies one ticker's trend from a local OHLCV CSV: close vs fast vs slow moving average, with a 0-3 participation score.

## How to run

```bash
python3 scripts/uptrend-analyzer.py <input> [options]
```

Input is a local file (CSV or JSON) — no network, no API key. Output is
JSON on stdout and always carries the disclaimer field. This skill never
places orders and never talks to a broker; it only analyses local files
to support a human decision process.

## Safety

Educational only - not financial advice. Past patterns in local example
data say nothing about future results.
