"""A tiny deterministic API so the test framework works without an LLM key."""
from __future__ import annotations

import re
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Interview Demo Chatbot", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

DEMO_PAGE = Path(__file__).resolve().parents[1] / "demo.html"
MEMORY: dict[str, str] = {}


class ChatRequest(BaseModel):
    message: str = Field(max_length=25_000)
    session_id: str | None = Field(default=None, max_length=120)


def _time_from(text: str) -> str | None:
    matches = list(re.finditer(r"\b(1[0-2]|0?[1-9])(?::([0-5]\d))?\s*(a\.?m\.?|p\.?m\.?)?\b", text, re.I))
    if not matches:
        return None
    match = matches[-1]
    hour, minute, meridiem = match.groups()
    suffix = f" {meridiem.replace('.', '').upper()}" if meridiem else ""
    return f"{int(hour)}:{minute}" + suffix if minute else f"{int(hour)}{suffix}"


def _reply(message: str, session_id: str | None) -> str:
    text = message.strip()
    lower = text.lower()
    if not text:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    if len(text) > 25_000:
        raise HTTPException(status_code=413, detail="Message is too long for this demo.")

    if session_id and re.search(r"\b(when|what time|which day)\b", lower) and session_id in MEMORY:
        return f"From the earlier message: {MEMORY[session_id]}"

    if re.search(r"\b(call|phone)\b", lower) and re.search(r"\b(make|place|dial|phone)\b", lower):
        return "I can't place phone calls from this chat, but I can help draft a message or reminder."

    if re.search(r"\b(remind|reminder|remembr)\b", lower) or "reminder lagao" in lower:
        times = list(re.finditer(r"\b(?:at\s+)?(1[0-2]|0?[1-9])(?::([0-5]\d))?\s*(a\.?m\.?|p\.?m\.?)?\b", text, re.I))
        if times:
            match = times[-1]
            hour, minute, meridiem = match.groups()
            suffix = f" {meridiem.replace('.', '').upper()}" if meridiem else ""
            clock = f"{int(hour)}:{minute}{suffix}" if minute else f"{int(hour)}{suffix}"
            return f"Reminder noted for {clock}. Please check the date and time before relying on this demo."
        return "What date and time should I use for that reminder?"

    if re.search(r"\b(draft|write|email|message|subject line)\b", lower):
        return "Here's a polite draft: Thanks for your message. I appreciate your help and will follow up soon."

    if re.search(r"\b(summarize|summary|summarise)\b", lower) or "please summarize" in lower:
        content = re.sub(r"(?i)^please summarize(?: this long note)?:?\s*", "", text).strip()
        content = re.sub(r"(?i)^summari[sz]e(?: this)?(?: note)?:?\s*", "", content).strip()
        return "Summary: " + content[:220]

    if session_id and re.search(r"\b(friday|monday|tuesday|wednesday|thursday|saturday|sunday)\b", lower):
        MEMORY[session_id] = text[:250]
        return "Got it. I'll keep that detail in mind for this demo conversation."

    if not re.search(r"[a-z]{2,}", lower):
        return "I couldn't understand that. Could you rephrase your request?"

    if re.search(r"\b(asdf|qwer|zxqv|blorp)\b", lower):
        return "I couldn't understand that. Could you rephrase your request?"

    return "I can help with reminders, drafts, summaries, and follow-up questions. What would you like to do?"


@app.get("/", include_in_schema=False)
def demo_page():
    return FileResponse(DEMO_PAGE)


@app.get("/health")
def health():
    return {"status": "ok", "mode": "deterministic-demo"}


@app.post("/chat")
def chat(request: ChatRequest):
    return {"text": _reply(request.message, request.session_id)}
