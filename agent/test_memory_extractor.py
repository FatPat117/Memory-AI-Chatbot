import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import re

from memory_extractor import extract_memory


def visible_answer(text):
    """Drop qwen3's reasoning block so the check looks at the answer."""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()

cases = [
    {
        "name": "long-term personal fact",
        "user_message": "My name is Minh and I live in Hanoi. I am learning Python for a job.",
        "assistant_message": "Nice to meet you, Minh. I will remember that you live in Hanoi and are learning Python for work.",
        "expect_stored": True,
    },
    {
        "name": "temporary weather",
        "user_message": "What is the weather right now?",
        "assistant_message": "It is 31 degrees and sunny at this moment.",
        "expect_stored": False,
    },
    {
        "name": "one-off calculation",
        "user_message": "What is 17 times 23?",
        "assistant_message": "17 times 23 is 391.",
        "expect_stored": False,
    },
]


def looks_discarded(text):
    lowered = text.lower()
    markers = (
        "do not store",
        "don't store",
        "not store",
        "should not",
        "no useful",
        "not useful",
        "no long-term",
        "not long-term",
        "temporary",
        "skip",
        "none",
        "no memory",
        "nothing to store",
    )
    return any(marker in lowered for marker in markers)


failures = []

for case in cases:
    print("=" * 60)
    print(case["name"])
    print(f"User: {case['user_message']}")
    print(f"Assistant: {case['assistant_message']}")
    result = extract_memory(case["user_message"], case["assistant_message"])
    answer = visible_answer(result)
    print("Extractor:")
    print(answer)

    stored = not looks_discarded(answer)
    if case["expect_stored"] and not stored:
        failures.append(f"{case['name']}: expected a memory worth keeping")
    if not case["expect_stored"] and stored:
        failures.append(f"{case['name']}: expected the extractor to discard this")
    if case["expect_stored"] and "minh" not in answer.lower():
        failures.append(f"{case['name']}: expected the extracted memory to mention Minh")

print("=" * 60)
if failures:
    print("FAILED")
    for failure in failures:
        print(f"- {failure}")
    raise SystemExit(1)

print("PASSED")
