# Checks

All runs below were made by the coding agent (Claude Code) with my key on December 22, 2026, using OpenRouter free models. Same `cases.json`, same code; only `CHAT_MODEL` changed. `max_tokens` is 1000.

## Offline checks of `parse_reply` (no API call)

| Reply | Expected | Observed |
|---|---|---|
| Plain JSON object | Accepted | Accepted |
| JSON inside a ` ```json ` fence | Accepted (spec allows one fence) | Accepted |
| JSON inside a bare ` ``` ` fence | Accepted | Accepted |
| Text before the JSON | Error: not valid JSON | Error: not valid JSON |
| `category: "refund"` | Error naming the value | `category 'refund' is not allowed` |
| `urgency: "urgent"` | Error naming the value | `urgency 'urgent' is not allowed` |
| Missing `reason` | Error naming the field | `missing field 'reason'` |
| Empty reply | Error: empty reply | `empty reply` |
| A JSON list | Error: not an object | `model reply was not a JSON object` |

## Eval results

| Run | Model | Passed | Failed case and how | Tokens in / out |
|---|---|---|---|---|
| 1 | `nvidia/nemotron-3.5-lightning:free` | 4/5 | Case 4 (ambiguous): empty reply; 1000 of 1000 output tokens used, no visible answer | 560 / 2842 |
| 2 | `nvidia/nemotron-3-ultra-550b-a55b:free` | 5/5 | none; case 4 answered `technical/high` | 701 / 665 |
| 3 | `nvidia/nemotron-3.5-lightning:free` (repeat) | 4/5 | Case 4 again: empty reply, 1000/1000 output tokens | 560 / 2587 |
| — | Local model | not run | no local model installed | — |

Per-case answers, both models: 1 `billing/medium`, 2 `technical/high`, 3 `sales/low`, 5 `unknown/low`. Ultra answered case 4 `technical/high`.

## Was each failure the case or the model?

- **Case 4 on lightning: a real model failure, not a judgment call.** The case accepts either `billing` or `technical`, so any valid answer would have passed. The model produced no answer at all: it spent the whole 1000-token output budget on hidden reasoning, twice in a row, only on the one message that fits two categories. I did not change the case to make it pass. Raising `max_tokens` might help, but that would be a design change to the spec, not a fix to the case.
- No other failures.

## Notes

- Provider records: I did not compare these runs against the OpenRouter Activity page this week; token counts above are what the API returned. Cost: $0 (free models).
- The class models (`minimax/minimax-m3`, `xiaomi/mimo-v2.6-flash`) were not used: the account has no purchased credits (HTTP 402 last week).
