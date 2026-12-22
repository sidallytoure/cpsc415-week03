import json
import os
import sys
import urllib.error
import urllib.request

CATEGORIES = {"billing", "technical", "sales", "unknown"}
URGENCIES = {"low", "medium", "high"}

SYSTEM_PROMPT = """You classify customer-support messages.
Answer only with a JSON object with exactly these fields:
- "category": one of "billing", "technical", "sales", "unknown"
- "urgency": one of "low", "medium", "high"
- "reason": one sentence explaining the classification
Use "unknown" only when the message is not a support request at all.
If a message fits two categories, pick the more likely one.
Urgency is "high" when something is broken right now."""


class ClassifyError(Exception):
    pass


def parse_reply(text):
    """Turn the model's reply into a checked dict, or raise ClassifyError."""
    if text is None or not text.strip():
        raise ClassifyError("empty reply")
    text = text.strip()

    # The only cleanup allowed by the spec: remove one Markdown code fence around the whole reply.
    if text.startswith("```") and text.endswith("```") and len(text) > 6:
        text = text[3:-3].strip()
        if text.startswith("json"):
            text = text[4:].strip()

    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        raise ClassifyError(f"model reply was not valid JSON: {text!r}")
    if not isinstance(result, dict):
        raise ClassifyError(f"model reply was not a JSON object: {text!r}")

    for field in ("category", "urgency", "reason"):
        if field not in result:
            raise ClassifyError(f"missing field {field!r}")
    if result["category"] not in CATEGORIES:
        raise ClassifyError(f"category {result['category']!r} is not allowed")
    if result["urgency"] not in URGENCIES:
        raise ClassifyError(f"urgency {result['urgency']!r} is not allowed")
    return result


def classify(message):
    """Ask the model to classify one message. Returns (result, usage, model)."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    base_url = os.environ.get("CHAT_BASE_URL")
    model = os.environ.get("CHAT_MODEL")
    for name, value in [("OPENROUTER_API_KEY", api_key), ("CHAT_BASE_URL", base_url), ("CHAT_MODEL", model)]:
        if not value:
            raise ClassifyError(f"{name} is not set")

    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": message},
        ],
        "max_tokens": 1000,
    }
    request = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request) as response:
            data = json.load(response)
    except urllib.error.HTTPError as e:
        raise ClassifyError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')}")
    except urllib.error.URLError as e:
        raise ClassifyError(f"could not reach {base_url}: {e.reason}")

    usage = data.get("usage", {})
    text = data["choices"][0]["message"].get("content")
    try:
        result = parse_reply(text)
    except ClassifyError as e:
        raise ClassifyError(f"{e} (tokens in {usage.get('prompt_tokens')}, out {usage.get('completion_tokens')})")
    return result, usage, data.get("model")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit('Error: no message given. Usage: python3 classify.py "support message"')
    try:
        result, usage, model = classify(sys.argv[1])
    except ClassifyError as e:
        sys.exit(f"Error: {e}")
    print(json.dumps(result))
    print(f"Model: {model} | Input tokens: {usage.get('prompt_tokens')} | Output tokens: {usage.get('completion_tokens')}")
