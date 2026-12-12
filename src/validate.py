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
    """Returns (line number, row) pairs, or exits with a plain message."""
    path = ROOT / "data" / name
    try:
        text = path.read_text()
    except OSError as exc:
        print("error: cannot read %s (%s)" % (path, exc.strerror or exc), file=sys.stderr)
        sys.exit(1)
    rows = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            print("error: %s line %d is not valid JSON" % (name, number), file=sys.stderr)
            sys.exit(1)
        if not isinstance(row, dict):
            print("error: %s line %d is not a JSON object" % (name, number), file=sys.stderr)
            sys.exit(1)
        rows.append((number, row))
    return rows


def main():
    problems = 0
    seen = {}
    counts = Counter()
    totals = {}
    for name in ("train.jsonl", "test.jsonl"):
        rows = load(name)
        totals[name] = len(rows)
        for number, row in rows:
            text = row.get("instruction")
            if not isinstance(text, str) or not text.strip():
                print("%s line %d: instruction must be a non-empty string" % (name, number))
                problems += 1
                continue
            err = check_plan(row.get("plan"))
            if err:
                print("%s line %d: %s" % (name, number, err))
                problems += 1
                continue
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
