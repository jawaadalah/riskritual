---
name: position-sizer
description: Pure calculation: account size, risk percent, entry and stop in - whole shares and true risk percent out. No I/O beyond the input JSON.
area: Risk Gates
data_needs: json
---

# Position Sizer

Pure calculation: account size, risk percent, entry and stop in - whole shares and true risk percent out. No I/O beyond the input JSON.

## How to run

```bash
python3 scripts/position-sizer.py <input> [options]
```

Input is a local file (CSV or JSON) — no network, no API key. Output is
JSON on stdout and always carries the disclaimer field. This skill never
places orders and never talks to a broker; it only analyses local files
to support a human decision process.

## Safety

Educational only - not financial advice. Past patterns in local example
data say nothing about future results.
