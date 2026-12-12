# Scores raw model output against the gold plans in test.jsonl.
#
# Predictions file: one JSON object per line, {"instruction": ..., "output": ...}
# where output is exactly what the model generated, unedited.
#
#   python src/evaluate.py --preds examples/sample-preds.jsonl

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from schema import check_plan

ROOT = Path(__file__).resolve().parent.parent


def fail(message):
    print("error: %s" % message, file=sys.stderr)
    sys.exit(1)


def read_rows(path, label):
    """Read a JSON-lines file, failing with a plain message on bad input."""
    try:
        text = Path(path).read_text()
    except OSError as exc:
        fail("cannot read %s file %s (%s)" % (label, path, exc.strerror or exc))
    rows = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            fail("%s line %d is not valid JSON" % (label, number))
        if not isinstance(row, dict):
            fail("%s line %d is not a JSON object" % (label, number))
        rows.append((number, row))
    return rows


def read_output(text):
    text = text.strip()
    try:
        return json.loads(text)
    except ValueError:
        pass
    # models like to wrap the plan in a sentence or a code fence sometimes.
    # take the outermost braces and try once more before giving up
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except ValueError:
            return None
    return None


def score(preds_path, gold_path=ROOT / "data" / "test.jsonl"):
    gold = {}
    for number, row in read_rows(gold_path, "gold"):
        instruction = row.get("instruction")
        if not isinstance(instruction, str) or "plan" not in row:
            fail('gold line %d needs a string "instruction" and a "plan"' % number)
        gold[instruction] = row["plan"]

    total = valid_json = schema_ok = exact = 0
    missing = []
    for number, row in read_rows(preds_path, "preds"):
        instruction = row.get("instruction")
        output = row.get("output")
        if not isinstance(instruction, str):
            fail('preds line %d needs a string "instruction"' % number)
        if not isinstance(output, str):
            fail('preds line %d needs a string "output"' % number)
        if instruction not in gold:
            missing.append(instruction)
            continue
        total += 1
        plan = read_output(output)
        if plan is None:
            continue
        valid_json += 1
        if check_plan(plan) is not None:
            continue
        schema_ok += 1
        if plan == gold[instruction]:
            exact += 1
    if missing:
        print("warning: %d predictions had no gold row and were skipped" % len(missing))
    if total == 0:
        print("nothing to score")
        return
    print("scored %d predictions" % total)
    print("  valid JSON:   %.1f%%" % (100 * valid_json / total))
    print("  schema valid: %.1f%%" % (100 * schema_ok / total))
    print("  exact match:  %.1f%%" % (100 * exact / total))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preds", required=True)
    ap.add_argument("--gold", default=str(ROOT / "data" / "test.jsonl"))
    args = ap.parse_args()
    score(args.preds, args.gold)
