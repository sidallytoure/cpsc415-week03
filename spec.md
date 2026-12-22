# Spec

## Intent
[`intent/classifier.md`](intent/classifier.md).

## Components

### Classifier (`classify.py`), with its eval runner (`eval.py`)
- **What it does:** sends one support message to a chat model with instructions to answer only with a JSON object of `category`, `urgency`, and `reason`; checks the reply; prints the JSON and a usage line. `eval.py` runs the same classification on the five cases in `cases.json` and prints PASS or FAIL per case and a summary.
- **Language:** Python 3.12+, standard library (`json`, `urllib.request`, `os`, `sys`). **Why:** the course allows Python or Java. Python's `json` module parses the reply with no extra code; Java's standard library has no JSON parser, so it would need a hand-written parser or one library jar. Python also continues from last week's `chat.py`.
- **Model:** `nvidia/nemotron-3.5-lightning:free` (default) compared with `nvidia/nemotron-3-ultra-550b-a55b:free`. **Why:** both worked last week while other free models were rate-limited. Lightning is the small, fast one; ultra is the large one. Last week, on the same question, lightning used 389 output tokens (mostly hidden reasoning) and ultra used 47. The class models (`minimax/minimax-m3`, `xiaomi/mimo-v2.6-flash`) need purchased credits, which my account does not have.
- **Interfaces:**
  - `python3 classify.py "message"` prints the JSON object on one line, then `Model: … | Input tokens: … | Output tokens: …`.
  - `python3 eval.py` reads `cases.json` and prints one line per case and a summary line with cases passed and total tokens in and out.
  - Environment: `OPENROUTER_API_KEY`, `CHAT_BASE_URL`, `CHAT_MODEL`.
  - `cases.json`: a list of `{ "message", "expected_category" (list of accepted values), "expected_urgency" (optional), "purpose" }`.
- **Dependencies:** none outside the standard library.

## Behavior
The five eval cases. Each checks `category` against the accepted values; a case may also name a required `urgency` (`cases.json` field `expected_urgency`). Every case also requires a valid reply: JSON with all three fields, `urgency` in {low, medium, high}.

1. **Billing:** a double charge on a card yields `billing`.
2. **Technical:** an app that crashes on every login right now yields `technical` with `high` urgency. Both must match for PASS.
3. **Sales:** a question about pricing for a larger team plan yields `sales`.
4. **Ambiguous:** a message that is both a billing and a technical problem (for example, the payment page errors so the customer cannot pay) accepts `billing` or `technical`.
5. **Not a support request:** a message unrelated to the product (for example, a cookie recipe question) yields `unknown`.

## Failure handling
- **Code fence:** if the whole reply is one Markdown code fence (```` ```json … ``` ```` or ```` ``` … ``` ````), the fence is removed and the inside is parsed. This is the only cleanup.
- **Reply is not JSON** after that, including JSON with other text around it: print `Error: model reply was not valid JSON` and the raw reply, exit 1. No repair. In the eval, that case is FAIL, and the runner continues to the next case.
- **A field is missing, or a value is outside the allowed set** (for example `category: "refund"`): print an error naming the field and value, exit 1. Eval: FAIL.
- **Empty reply** (content is `null` or blank, for example when reasoning used the whole output budget): print `Error: empty reply` with the token counts, exit 1. Eval: FAIL.
- **Missing environment variable or no message argument:** clear error, exit 1, no API call.
- **HTTP error** (401 bad key, 402 no credits, 429 rate limit): print status and server message, exit 1. No retries. Eval: FAIL for that case, labelled with the HTTP status so it is not confused with a wrong answer.

## Cost estimate
Last week a one-question call used about 37 input tokens and 47 to 389 output tokens. The classifier's instructions add roughly 150 tokens, so one call is about 200 input and 50 to 500 output tokens. One eval run is 5 calls, about 1,000 input and up to 2,500 output tokens. On `:free` models the cost is $0 per run, limited by rate limits rather than money; a paid model at around $1 per million output tokens would cost well under one cent per eval run.

## Out of scope
From the intent: reading messages from a file, inbox, or stdin; retries; more than one message per run; a web page. Also ruled out by this design: OpenRouter's `response_format` structured-output parameter (not every model honors it; the lab lists it as optional extra work).
