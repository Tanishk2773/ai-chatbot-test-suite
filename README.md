# AI Chatbot Test Automation Framework

![Tests](https://github.com/Tanishk2773/ai-chatbot-test-suite/actions/workflows/tests.yml/badge.svg)

An automated API test suite built with **Python, pytest, requests, and GitHub Actions**. It exercises reminder, drafting, summarization, and follow-up tasks across clear English, Hinglish, typos, emoji input, long messages, performance limits, and error cases.

> **Interview demo:** This repository includes a local, deterministic mock chatbot and an interactive demo page. The demo lets you chat with the mock and run a small live check suite. Results from the mock demonstrate the framework; they are not claims about an external AI product.

## Why this project

Real users mix languages, make typos, send incomplete instructions, and expect quick replies. This project turns those situations into repeatable API checks. The same tests run locally and on every GitHub push or pull request.

## System under test

- **Default:** Included local FastAPI mock at `http://127.0.0.1:<port>/chat`; tests launch it automatically.
- **External chatbot:** Set `CHATBOT_API_URL` to a compatible `POST /chat` endpoint. Optionally set `CHATBOT_API_KEY` in your shell. Never commit secrets.
- **Request:** `{"message":"...", "session_id":"optional conversation id"}`
- **Response:** `{"text":"..."}`
- **Test period:** Automated project checks are runnable on demand. No external chatbot results are claimed until you configure and test one.

## What is tested

| Area | Examples |
|---|---|
| Functional | Reminders, drafting, summarizing, and follow-up context |
| Input styles | Clean English, Hinglish, typos, slang, emoji-only, and long input |
| Performance | Response time under the per-case limit in `test_data/prompts.csv` |
| Error handling | Empty input, gibberish, contradictory instructions, and unsupported actions |
| Regression | Repeatable prompts with keyword and latency checks |

## Project structure

```text
ai-chatbot-test-suite/
├── tests/
│   ├── test_functional.py
│   ├── test_input_styles.py
│   ├── test_performance.py
│   └── test_error_handling.py
├── test_data/prompts.csv
├── docs/test_plan.md
├── docs/weekly_summary_template.md
├── .github/workflows/tests.yml
├── .github/ISSUE_TEMPLATE/bug_report.md
├── mock_bot/app.py
├── conftest.py
├── demo.html
└── requirements.txt
```

## Setup

Requires Python 3.10 or newer.

```bash
git clone https://github.com/Tanishk2773/ai-chatbot-test-suite.git
cd ai-chatbot-test-suite
python -m venv venv
# Windows PowerShell: .\venv\Scripts\Activate.ps1
# macOS/Linux: source venv/bin/activate
python -m pip install -r requirements.txt
```

## Run the tests

```bash
# Run the full suite. If CHATBOT_API_URL is unset, pytest starts the local mock.
pytest -v

# Generate a self-contained HTML report.
pytest --html=report.html --self-contained-html

# Run one category.
pytest tests/test_input_styles.py -v
```

To test another chatbot, provide a compatible endpoint before running pytest:

```powershell
# Windows PowerShell
$env:CHATBOT_API_URL = "https://your-host.example/chat"
$env:CHATBOT_API_KEY = "your-secret"
pytest -v
```

```bash
# macOS/Linux
export CHATBOT_API_URL="https://your-host.example/chat"
export CHATBOT_API_KEY="your-secret"
pytest -v
```

The API accepts a JSON `message` and returns a JSON `text` field. A `session_id` is supplied for context tests. Do not put real credentials in source files or test data.

## Open the interview demo

Start the included mock server, then open the demo in your browser:

```bash
python -m uvicorn mock_bot.app:app --reload
```

Visit <http://127.0.0.1:8000/>. Try one of the prompt chips, then choose **Run demo checks** to execute a small prompt set against the live local API. The page displays the actual response, latency, and keyword-check result. The mock is deliberately simple and deterministic so the walkthrough works without an account or API key.

## Test data format

Prompts live in `test_data/prompts.csv`, so cases can be added without editing test code.

| id | category | prompt | expected_keyword | max_seconds |
|---|---|---|---|---:|
| TC-001 | reminder | Remind me to call the vendor tomorrow at 4 PM | 4 PM | 5 |
| TC-014 | hinglish | Kal 4 baje vendor ko call karne ka reminder lagao | 4 PM | 5 |
| TC-027 | emoji | 😀😀😀 | *(empty; ask for clarification)* | 5 |

## Continuous integration

Every push and pull request runs the suite in `.github/workflows/tests.yml`. CI uses the included local mock by default. The badge at the top links to this repository's latest workflow status.

## Bug tracking

Use the GitHub issue form in `.github/ISSUE_TEMPLATE/bug_report.md`. Capture the title, severity, steps, expected and actual behavior, evidence, and status. Retest a fix with the original steps and record the outcome before closing the issue.

## Results summary

No external chatbot results are recorded yet. Run the suite and update this section with observed results before presenting external product findings.

- Test cases in the automated suite: see `pytest --collect-only -q`
- External chatbot tests executed: Not run
- External chatbot pass rate: Not available
- Bugs logged: None recorded
- Bugs fixed and retested: None recorded

**Top findings:** Add only after testing an identified chatbot and recording evidence.

## Skills demonstrated

- Test case design and parametrized test automation
- Python, pytest, and REST API testing
- CI with GitHub Actions
- Bug reporting, retesting, and weekly summaries
- Multilingual and edge-case test design

## Limitations

- The included mock is a deterministic demonstration service, not a production AI assistant.
- External LLM responses vary; tests check key content and response time rather than exact wording.
- Results only describe the configured chatbot, endpoint, and test period.
- Voice-style input is simulated with messy text, not real audio.

## Author

Tanish Khatokar | Interview portfolio demo
