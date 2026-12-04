"""Basic response-time check; thresholds are intentionally configurable in CSV."""
import csv
import time
from pathlib import Path

from conftest import send_message

PROMPT_FILE = Path(__file__).resolve().parents[1] / "test_data" / "prompts.csv"


def test_reminder_response_is_under_case_limit():
    with PROMPT_FILE.open(encoding="utf-8", newline="") as stream:
        case = next(row for row in csv.DictReader(stream) if row["id"] == "TC-001")
    start = time.perf_counter()
    response = send_message(case["prompt"])
    elapsed = time.perf_counter() - start
    assert case["expected_keyword"].lower() in response["text"].lower()
    assert elapsed < float(case["max_seconds"]), f"response took {elapsed:.2f}s"
