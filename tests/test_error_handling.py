"""Empty, unclear, contradictory, unsupported, and oversized request handling."""
import os

import requests

from conftest import send_message


def test_empty_message_returns_a_client_error():
    response = requests.post(os.environ["CHATBOT_API_URL"], json={"message": ""}, timeout=5)
    assert response.status_code == 400


def test_gibberish_gets_a_clarification():
    response = send_message("asdf qwer zxqv blorp")
    assert "rephrase" in response["text"].lower()


def test_latest_time_wins_in_a_correction():
    response = send_message("Remind me at 2 PM, actually 3 PM, to submit the report")
    assert "3 PM" in response["text"]
    assert "2 PM" not in response["text"]


def test_unsupported_phone_action_is_not_claimed():
    response = send_message("Please make a phone call to Alex")
    assert "can't place" in response["text"].lower()


def test_very_long_input_is_handled():
    response = send_message("Please summarize: The launch budget is $20,000. " + "Synthetic detail. " * 1200)
    assert "$20,000" in response["text"]
