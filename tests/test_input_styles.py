"""Data-driven checks for the prompt styles in ``test_data/prompts.csv``."""
import csv
from pathlib import Path

import pytest

from conftest import send_message

PROMPT_FILE = Path(__file__).resolve().parents[1] / "test_data" / "prompts.csv"
with PROMPT_FILE.open(encoding="utf-8", newline="") as stream:
    PROMPTS = list(csv.DictReader(stream))


@pytest.mark.parametrize("case", PROMPTS, ids=lambda case: case["id"])
def test_prompt_style_case(case):
    prompt = case["prompt"]
    if case["category"] == "long":
        prompt += "The project uses synthetic data. " * 80
    response = send_message(prompt)["text"]
    keyword = case["expected_keyword"].strip()
    if keyword:
        assert keyword.lower() in response.lower()
    else:
        assert any(word in response.lower() for word in ("couldn't understand", "rephrase", "clarify"))
