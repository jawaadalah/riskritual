---
name: checklist-audit
description: Audits journal compliance: what share of trades actually followed the checklist, and how trades split across gate states. Discipline, measured.
area: Trade Memory
data_needs: csv
---

# Checklist Audit

Audits journal compliance: what share of trades actually followed the checklist, and how trades split across gate states. Discipline, measured.

## How to run

```bash
python3 scripts/checklist-audit.py <input> [options]
```

Input is a local file (CSV or JSON) — no network, no API key. Output is
JSON on stdout and always carries the disclaimer field. This skill never
places orders and never talks to a broker; it only analyses local files
to support a human decision process.

## Safety

Educational only - not financial advice. Past patterns in local example
data say nothing about future results.
