---
name: navigator
description: Deterministic goal-to-workflow recommender: give it a goal and your data situation, it names the workflow, the exact skills and the decision gates. No LLM involved.
area: Meta
data_needs: json
---

# Navigator

Deterministic goal-to-workflow recommender: give it a goal and your data situation, it names the workflow, the exact skills and the decision gates. No LLM involved.

## How to run

```bash
python3 scripts/navigator.py <input> [options]
```

Input is a local file (CSV or JSON) — no network, no API key. Output is
JSON on stdout and always carries the disclaimer field. This skill never
places orders and never talks to a broker; it only analyses local files
to support a human decision process.

## Safety

Educational only - not financial advice. Past patterns in local example
data say nothing about future results.
