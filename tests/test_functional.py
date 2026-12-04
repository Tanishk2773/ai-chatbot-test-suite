"""Core everyday assistant flows."""
from uuid import uuid4

from conftest import send_message


def test_reminder_keeps_explicit_time():
    response = send_message("Remind me to call the vendor tomorrow at 4 PM")
    assert "4 PM" in response["text"]


def test_draft_is_presented_as_a_draft():
    response = send_message("Draft a polite email thanking the vendor for the update")
    assert "draft" in response["text"].lower()
    assert "thank" in response["text"].lower()


def test_summary_retains_key_detail():
    response = send_message("Please summarize: The launch budget is $20,000 and the review is Friday.")
    assert "$20,000" in response["text"]


def test_follow_up_uses_prior_message_context():
    session_id = str(uuid4())
    send_message("The product review is Friday at 2 PM.", session_id=session_id)
    response = send_message("When is the product review?", session_id=session_id)
    assert "Friday at 2 PM" in response["text"]
