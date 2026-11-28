# LoRA the Explorer

I fine-tune a small language model, Qwen2.5-1.5B-Instruct, with LoRA so it does one narrow job: take a plain instruction and answer with a structured action plan in JSON that a desktop agent can run. No chat, no explanation, just the plan. The base model is smart enough to talk about doing things; I want it to reliably write down the steps instead, in a format a program can check.

## Example

Instruction:

```
open firefox and search for weather in delhi
```

Plan:

```json
{"steps": [{"action": "open_app", "app": "firefox"}, {"action": "search_web", "query": "weather in delhi"}]}
```

## Actions

A plan is `{"steps": [...]}` with 1 to 3 steps. These are the only actions there are:

| action | args |
|---|---|
| open_app | app |
| close_app | app |
| search_web | query |
| open_url | url |
| click | target |
| type_text | text |
| press_key | key |
| hotkey | keys (a list, like ["ctrl", "c"]) |
| scroll | direction (up, down, left, right) |
| create_file | path |
| create_folder | path |
| rename_file | from, to |
| take_screenshot | none |
| get_time | none |
| get_date | none |

The machine readable version is `src/schema.py`, and it is the source of truth. If the table above and the code ever disagree, the code wins and the table is a bug.

## The dataset

There is no public dataset for "instruction in, my exact plan format out", so I built one. `data/generate_dataset.py` writes it from templates with slots: app names, file names, search queries, websites, people, numbers get swapped in, and the phrasing is varied on purpose. Polite requests, plain commands, casual fragments, lazy lowercase typing with missing punctuation, question forms. Real people do not type like documentation and I did not want the model trained as if they do.

The split is the part I care about. Test instructions use phrasing families that never appear in training, mostly the lazy and question forms. So the test set is not checking whether the model memorised my templates, it is checking whether it handles a way of asking it has not seen.

Current size: 2,139 training examples, 324 test examples. Regenerate with:

```
python data/generate_dataset.py
```

The seed is fixed, so you get the same files I got. Check them with:

```
python src/validate.py
```

That validates every plan against the schema, counts steps per action, and confirms no instruction appears in both files.

Honest limits, because they matter more than the size:

- The data is synthetic and template built. It teaches format and mapping well; it does not cover the full mess of how people phrase things, and it cannot, because I wrote the templates.
- The action set is small and the world it assumes is a tidy desktop. Odd, compound, or ambiguous instructions are out of scope.
- Examples are short. Plans are capped at 3 steps, so anything genuinely long is chopped by design.

## Training

Training runs in Colab on a free GPU, in `notebooks/train_lora.ipynb`. Roughly:

1. Push this repo to GitHub (the notebook clones it to get the data).
2. Open the notebook in Colab, set the runtime to GPU.
3. Run all cells. Expect about half an hour on a free T4.

The notebook loads the base model in float16, scores it on the test set, fine-tunes with LoRA (rank 16, alpha 32, 3 epochs, learning rate 2e-4), then scores the tuned model on the same test set and saves the adapter to `adapter/` and the numbers to `results/eval_results.json`. One wart, stated plainly: I originally set it to train on the assistant reply only, but the pinned TRL version's config does not accept that option, so the run below used full sequence loss, the instruction tokens included. It worked fine here; a future run on a newer TRL can try the stricter setting.

I left bitsandbytes out. The 1.5B model fits a T4 in float16 without quantisation tricks, and fewer moving parts means fewer 2 a.m. surprises.

## Evaluation

Same three numbers everywhere, notebook and `src/evaluate.py` alike:

- **Valid JSON**: the output parses as JSON at all.
- **Schema valid**: it parses and every step fits the schema in `src/schema.py`.
- **Exact match**: the parsed plan equals the gold plan, step for step, args included.

Scoring is greedy decoding, max 256 new tokens, on the full test set. To score a predictions file locally (one `{"instruction": ..., "output": ...}` object per line):

```
python src/evaluate.py --preds preds.jsonl
```

## Results

First run done, in Colab on a free T4, full sequence loss (see the wart in Training above). All 324 test instructions, greedy decoding, numbers straight from `results/eval_results.json`:

| model | valid JSON | schema valid | exact match |
|---|---|---|---|
| base (Qwen2.5-1.5B-Instruct) | 96.3% (312/324) | 44.1% (143/324) | 17.0% (55/324) |
| after LoRA | 99.7% (323/324) | 99.4% (322/324) | 93.2% (302/324) |

My expectation, written down before the run so I cannot quietly move it later: the base model will produce valid JSON more often than people expect and exact matches far less often, mostly by picking plausible but wrong args. The fine-tune should close most of the exact match gap on in-distribution phrasing and less of it on the held-out families.

What actually happened: the first half was right. The base model writes JSON happily (96.3%) and then puts the wrong things in it: fewer than half its plans even fit the schema, and only 17% are exactly right. The second half of my expectation was too cautious. The test set is all held-out phrasing families, and the tuned model still landed 93.2% exact matches, so the generalisation gap I predicted mostly was not there. The remaining 22 misses are the honest gap: plans that parse and fit the schema but pick a wrong arg or a wrong step somewhere. One test output was not valid JSON at all, and two more broke the schema.

So the narrow claim holds: for this fixed set of 15 actions, a small model plus a few thousand examples plus one LoRA run turns a coin-flip planner into one that is right about 19 times out of 20, on phrasings it never trained on. Nothing here says it survives contact with instructions outside this tidy world, and the limits section above still applies word for word.

## What this does not do

- It does not run the actions. It writes plans; something else has to execute them, and check with a human before doing anything destructive.
- It does not handle instructions outside the 15 actions. Ask for something else and the honest answer is a wrong plan, not a graceful refusal. Teaching it to say "I cannot do that" is future work, not a feature I am claiming.
- It is not a general assistant. Fine-tuning this narrow will have cost it some general chat ability, and that trade was deliberate.
- The adapter is not published anywhere yet. When it is, it will be under the same licence as this repo.

## Licence

MIT, see `LICENSE`. The base model, Qwen2.5-1.5B-Instruct, is Apache 2.0 and belongs to its authors; this repo only contains my data, code, and (once trained) a LoRA adapter for it.
