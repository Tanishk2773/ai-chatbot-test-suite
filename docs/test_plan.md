# Test Plan

## Goal

Check everyday chatbot behavior through an HTTP API using repeatable, synthetic prompts. The default run targets the included deterministic mock so contributors can execute the suite without a paid account or API key.

## Interface contract

- Request: `POST /chat` with JSON `{ "message": "...", "session_id": "optional" }`.
- Success response: HTTP 200 with JSON `{ "text": "..." }`.
- Empty message: HTTP 400 or an equivalent documented client error.
- Optional authentication: bearer token from `CHATBOT_API_KEY`.

## Coverage

| Area | Checks |
|---|---|
| Functional | Reminder time, draft generation, summary detail, follow-up context |
| Input style | English, Hinglish, typo, slang, emoji-only, and long text |
| Performance | Response time under the row limit in `test_data/prompts.csv` |
| Error handling | Empty input, gibberish, corrected time, unsupported call, long text |

## Execution

Run `pytest -v`. When `CHATBOT_API_URL` is unset, a session fixture chooses a free local port, starts `mock_bot.app`, waits for `/health`, and tears it down after the run. Set `CHATBOT_API_URL` to target a compatible external chatbot instead.

## Expected results and limits

Assertions check a small expected keyword or safe limitation message rather than exact LLM wording. The mock's behavior is deterministic and is useful for demonstrating automation mechanics; it does not validate an external model. For external runs, record endpoint/version, date, environment, actual output, and any intermittent reproduction rate before reporting findings.

## Privacy

Use synthetic prompts. Never commit credentials, private conversations, or unredacted evidence. Store credentials in environment variables or GitHub Actions secrets.
