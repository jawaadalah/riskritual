#!/usr/bin/env python3
import argparse, csv, json, sys
DISCLAIMER = "Educational only - not financial advice."
def r4(x):
    return None if x is None else round(float(x), 4)
def emit(obj):
    obj["disclaimer"] = DISCLAIMER
    print(json.dumps(obj, indent=2, sort_keys=True))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    a = ap.parse_args()
    text = open(a.input).read()
    missing = []
    if not text.startswith("---"):
        missing.append("frontmatter")
        fm = ""
    else:
        fm = text.split("---", 2)[1]
    for field in ("name:", "description:", "area:", "data_needs:"):
        if field not in fm:
            missing.append(field.rstrip(":"))
    for section in ("## How to run", "## Safety"):
        if section not in text:
            missing.append(section)
    emit({"skill": "skill-validator", "file": a.input.split("/")[-1],
          "valid": not missing, "missing": missing})
if __name__ == "__main__":
    main()
