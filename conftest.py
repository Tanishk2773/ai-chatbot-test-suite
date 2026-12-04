"""Shared HTTP client and local mock lifecycle for the automated test suite."""
from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
import requests

ROOT = Path(__file__).resolve().parent


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.fixture(scope="session", autouse=True)
def chatbot_service():
    """Use a configured API or launch the included mock for a self-contained run."""
    if os.getenv("CHATBOT_API_URL"):
        yield
        return

    port = _free_port()
    base_url = f"http://127.0.0.1:{port}"
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "mock_bot.app:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    os.environ["CHATBOT_API_URL"] = f"{base_url}/chat"
    try:
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if process.poll() is not None:
                pytest.fail("The local mock chatbot exited before it became ready.")
            try:
                if requests.get(f"{base_url}/health", timeout=0.5).ok:
                    break
            except requests.RequestException:
                time.sleep(0.15)
        else:
            pytest.fail("The local mock chatbot did not become ready within 15 seconds.")
        yield
    finally:
        os.environ.pop("CHATBOT_API_URL", None)
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


def send_message(prompt: str, session_id: str | None = None) -> dict:
    """Send a message to the configured ``POST /chat`` endpoint."""
    url = os.getenv("CHATBOT_API_URL", "http://127.0.0.1:8000/chat")
    headers = {"Accept": "application/json"}
    api_key = os.getenv("CHATBOT_API_KEY")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    payload = {"message": prompt}
    if session_id:
        payload["session_id"] = session_id
    response = requests.post(url, json=payload, headers=headers, timeout=10)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict) or not isinstance(data.get("text"), str):
        raise ValueError("Chatbot response must be JSON with a string 'text' field.")
    return data
