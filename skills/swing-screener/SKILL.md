---
name: swing-screener
description: A simplified volatility-contraction check on a local OHLCV CSV: is the recent range shrinking versus the prior range while price sits near its highs?
area: Trade Planning
data_needs: csv
---

# Swing Screener (VCP-lite)

A simplified volatility-contraction check on a local OHLCV CSV: is the recent range shrinking versus the prior range while price sits near its highs?

## How to run

```bash
python3 scripts/swing-screener.py <input> [options]
```

Input is a local file (CSV or JSON) — no network, no API key. Output is
JSON on stdout and always carries the disclaimer field. This skill never
places orders and never talks to a broker; it only analyses local files
to support a human decision process.

## Safety

Educational only - not financial advice. Past patterns in local example
data say nothing about future results.
