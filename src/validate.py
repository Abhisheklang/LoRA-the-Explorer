# Checks both dataset files against the schema and against each other.
# Run from the repo root: python src/validate.py

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from schema import check_plan

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    rows = []
    with open(ROOT / "data" / name) as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def main():
    problems = 0
    seen = {}
    counts = Counter()
    totals = {}
    for name in ("train.jsonl", "test.jsonl"):
        rows = load(name)
        totals[name] = len(rows)
        for i, row in enumerate(rows, 1):
            err = check_plan(row.get("plan"))
            if err:
                print("%s line %d: %s" % (name, i, err))
                problems += 1
                continue
            text = row["instruction"]
            if text in seen:
                print("instruction in both files (or twice): %r" % text)
                problems += 1
            seen[text] = name
            for step in row["plan"]["steps"]:
                counts[step["action"]] += 1
    for name, n in totals.items():
        print("%s: %d examples" % (name, n))
    print("\nsteps per action, train and test combined:")
    for action, n in counts.most_common():
        print("  %-15s %d" % (action, n))
    if problems:
        print("\n%d problem(s) found" % problems)
        sys.exit(1)
    print("\nno problems. every plan fits the schema, no instruction leaks across the split.")


if __name__ == "__main__":
    main()
