# Scores raw model output against the gold plans in test.jsonl.
#
# Predictions file: one JSON object per line, {"instruction": ..., "output": ...}
# where output is exactly what the model generated, unedited.
#
#   python src/evaluate.py --preds preds.jsonl

import argparse
import json
from pathlib import Path

from schema import check_plan

ROOT = Path(__file__).resolve().parent.parent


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
    with open(gold_path) as f:
        for line in f:
            row = json.loads(line)
            gold[row["instruction"]] = row["plan"]

    total = valid_json = schema_ok = exact = 0
    missing = []
    with open(preds_path) as f:
        for line in f:
            row = json.loads(line)
            if row["instruction"] not in gold:
                missing.append(row["instruction"])
                continue
            total += 1
            plan = read_output(row["output"])
            if plan is None:
                continue
            valid_json += 1
            if check_plan(plan) is not None:
                continue
            schema_ok += 1
            if plan == gold[row["instruction"]]:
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
