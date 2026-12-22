# Week 3: Support-message classifier with a five-case eval

`classify.py` sends one customer-support message to a model and prints JSON with `category` (billing, technical, sales, unknown), `urgency` (low, medium, high), and a one-sentence `reason`. `eval.py` runs it on the five cases in `cases.json` and prints PASS or FAIL per case. Chain: [intent](intent/classifier.md) → [spec](spec.md). Results: [CHECKS.md](CHECKS.md).

## How to run

Python 3.12+, standard library only.

```zsh
read -s "OPENROUTER_API_KEY?Paste your OpenRouter key (hidden): "
export OPENROUTER_API_KEY
export CHAT_BASE_URL=https://openrouter.ai/api/v1
export CHAT_MODEL="nvidia/nemotron-3-ultra-550b-a55b:free"

python3 classify.py "I was charged twice this month"   # one message
python3 eval.py                                         # the five cases
```

Change only `CHAT_MODEL` to compare models. A bad reply (not JSON, empty, a missing field, or a value outside the allowed sets) prints `Error: ...` and exits 1; in the eval it counts as FAIL and the run continues.

## The five cases

| # | Message (short) | Accepts | What it catches |
|---|---|---|---|
| 1 | Charged twice, wants a refund | billing | A clear billing case is recognized |
| 2 | App crashes on every login right now | technical + `high` | Clear technical case, and that "broken right now" gives high urgency |
| 3 | Team of 40 asking business-plan pricing | sales | A clear sales case is not mistaken for billing |
| 4 | Payment page errors, can't renew | billing or technical | A message that fits two categories still gets one valid answer |
| 5 | Cookie recipe question | unknown | The model does not force a non-support message into a category |

## Two models compared

| Model | Passed | Failed | Tokens in / out |
|---|---|---|---|
| `nvidia/nemotron-3.5-lightning:free` | 4/5 (twice) | Case 4: empty reply, all 1000 output tokens spent on hidden reasoning | 560 / 2842, then 560 / 2587 |
| `nvidia/nemotron-3-ultra-550b-a55b:free` | 5/5 | — | 701 / 665 |

Both models gave the same answers on cases 1, 2, 3, and 5. On the ambiguous case 4, lightning used its whole output budget without answering, in both runs, while ultra answered `technical/high` and used about a quarter as many output tokens over the full eval. These are observations from three runs, not a benchmark.

The class models were not used: my OpenRouter account has no purchased credits, so all runs used free models (cost $0).

## Corrections I made

- **Intent:** resolved the two open questions: `reason` is one sentence with no word limit, and when a message fits two categories the model picks one instead of answering `unknown`.
- **Spec:** the draft treated JSON wrapped in a Markdown code fence as invalid. The agent pointed out that many models wrap JSON that way, and I changed it to accept one fence around the whole reply, since rejecting it would fail answers that were otherwise correct. I also made case 2 require `high` urgency, because "high when something is broken right now" is a rule from my intent and should be checked, not just recorded. I updated the intent to match the fence change so the two do not disagree.

## One line I can explain

```python
text = text[3:-3].strip()
```

In `parse_reply` in `classify.py`: if the whole reply starts and ends with three backticks, this slices them off (`[3:-3]` drops the first three and last three characters) and trims whitespace, leaving what was inside the fence. The next lines drop a leading `json` language tag, and then `json.loads(text)` parses it. Anything else around the JSON is not cleaned up, so "Here you go: {...}" is still an error.

## Harness

Coding agent: Claude Code (Claude Opus 5.5) in VS Code, not `orclaude`. The eval runs were made by the agent with my key.
