import json
import os

from classify import ClassifyError, classify

with open("cases.json") as f:
    cases = json.load(f)

passed = 0
tokens_in = 0
tokens_out = 0
model = os.environ.get("CHAT_MODEL")

for number, case in enumerate(cases, start=1):
    expected = "/".join(case["expected_category"])
    try:
        result, usage, model = classify(case["message"])
    except ClassifyError as e:
        print(f"FAIL  {number} {expected:<18} error: {e}")
        continue

    tokens_in += usage.get("prompt_tokens") or 0
    tokens_out += usage.get("completion_tokens") or 0
    got = f"{result['category']}/{result['urgency']}"

    # A case passes when the category is one of the accepted ones and, if given, the urgency matches.
    ok = result["category"] in case["expected_category"]
    if "expected_urgency" in case and result["urgency"] != case["expected_urgency"]:
        ok = False

    if ok:
        passed += 1
        print(f"PASS  {number} {expected:<18} -> {got}")
    else:
        want = expected + (f"/{case['expected_urgency']}" if "expected_urgency" in case else "")
        print(f"FAIL  {number} {expected:<18} -> got {got} (expected {want})")

print(f"Model: {model} | Passed {passed}/{len(cases)} | Tokens in: {tokens_in} out: {tokens_out}")
