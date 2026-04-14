# Computer-Use AI Agent

## 1. Overview
This project provides a Python-based **computer-use agent** that follows a loop:

1. Capture screenshot.
2. Ask an LLM for the next action.
3. Execute one safe action.
4. Repeat until complete or max steps reached.

The codebase is organized into a reusable package (`computer_agent`) and a simple root entrypoint (`main.py`).

---

## 2. Project Structure

- `computer_agent/agent.py` — main orchestration loop (`ComputerUseAgent`).
- `computer_agent/ai_brain.py` — model interaction and JSON action validation.
- `computer_agent/computer.py` — local system actions (mouse, keyboard, app open, screenshot).
- `computer_agent/config.py` — runtime config and API key lookup.
- `computer_agent/main.py` — CLI parsing and run modes.
- `main.py` — root launcher delegating to package CLI.
- `tests/test_agent_core.py` — core safety/parser tests.

---

## 3. Installation

### 3.1 Python setup
Use Python 3.11+ recommended.

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3.2 Dependencies
```bash
pip install -r computer_agent/requirements.txt
```

---

## 4. Configuration

### 4.1 Required API key
Pick one provider:

- OpenAI: `OPENAI_API_KEY`
- Google: `GOOGLE_API_KEY`

### 4.2 Optional environment settings

- `AGENT_PROVIDER` (default: `openai`)
- `AGENT_MODEL` (default: `gpt-4o`)
- `AGENT_MAX_STEPS` (default: `50`)
- `AGENT_SAFE_MODE` (`1`/`0`, default: `1`)

Example:

```bash
export OPENAI_API_KEY="..."
export AGENT_PROVIDER="openai"
export AGENT_MODEL="gpt-4o"
```

---

## 5. Usage

### 5.1 Show CLI help
```bash
python main.py --help
```

### 5.2 Run one task
```bash
python main.py "Open browser and search weather"
```

### 5.3 Interactive mode
```bash
python main.py
```
Then type tasks at the `Task>` prompt.

---

## 6. Safety Model

- Action whitelist is enforced (`move_mouse`, `click`, `type`, `press`, `hotkey`, `open_app`, `wait`, `done`).
- Unknown actions are rejected.
- `safe_mode` can require confirmation before `open_app`.
- Blocked key filtering prevents disallowed keys/hotkeys.

---

## 7. Headless/CI Behavior

`pyautogui` is imported lazily inside `ComputerController` so non-GUI checks and tests can run even when GUI/display access is unavailable.

> Note: Real screenshot and UI control still require a graphical environment.

---

## 8. Testing

```bash
python -m pytest -q
```

Current tests verify:
- JSON extraction from model responses.
- Unsupported action rejection.
- Blocked key safety handling.

---

## 9. Troubleshooting

### Missing API key
If you see `Missing API key`, export the correct key env var for your selected provider.

### GUI errors / no display
If screenshot or UI actions fail in Linux servers/CI, run in a desktop session (or virtual display) for full end-to-end automation.

### Model returned bad format
The brain attempts relaxed parsing, but still requires valid JSON with keys:
- `rationale`
- `action`

