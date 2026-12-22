# Intent: support-message classifier

## Goal
A command-line program that takes one customer-support message and prints JSON with three fields: `category` (billing, technical, sales, or unknown), `urgency` (low, medium, or high), and `reason` (one sentence). An eval runs it on five known messages so I can see how well a model does.

## Who it is for
Me, for this class: a support team would use something like it to route incoming messages, but this version is a lab exercise in asking a model for data instead of prose.

## Constraints
- Python, standard library only.
- The message is given as a command-line argument, like last week's chat client.
- The key comes from `OPENROUTER_API_KEY`; base URL and model from `CHAT_BASE_URL` and `CHAT_MODEL`.
- `urgency` is `high` when something is broken right now; otherwise `medium` or `low`.
- `reason` is one sentence; no word limit.
- When a message fits two categories, the model picks the more likely one. `unknown` is only for messages that are not a support request.
- If the model's reply is not valid JSON, is empty, or has a value outside the allowed sets, the program prints a clear error and exits. It does not guess or repair the reply, except that JSON wrapped in a Markdown code fence is accepted.
- Free OpenRouter models only; my key has a $5 limit and the account has no credits.

## Not in scope
- Reading messages from a file, an inbox, or standard input.
- Retries when a reply is bad.
- More than one message per run.
- A web page.

## Success looks like
1. A clearly billing, technical, or sales message gets that category.
2. A message that is not a support request at all gets `unknown`.
3. The five-case eval runs against two models and prints PASS or FAIL for each case plus a summary.

## Open questions
None. Resolved in review: `reason` is one sentence with no word limit; when unsure between two categories the model picks one rather than answering `unknown`.

**Approved by:** Abdel-Rhamane Sidally Touré, December 22, 2026
