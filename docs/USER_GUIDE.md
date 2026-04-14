# Computer-Use Agent User Guide

**Document Version:** 1.0  
**Audience:** Developers, QA, and operators

## Executive Summary
The Computer-Use Agent automates simple desktop workflows by using an LLM to choose one action at a time from screenshots and short action history. It is designed to be conservative and safety-aware.

## Functional Workflow
1. The agent captures the current screen.
2. It sends `goal + screenshot + recent history` to the selected model.
3. The model returns one JSON action.
4. The runtime validates action safety and executes it.
5. The loop continues until `done` or max steps.

## Supported Action Types
- `move_mouse`
- `click`
- `type`
- `press`
- `hotkey`
- `open_app`
- `wait`
- `done`

## Runtime Controls
- **Safe Mode:** can require explicit user confirmation for app launches.
- **Blocked Keys:** configurable list to reject dangerous key presses/hotkeys.
- **Max Steps:** limits loop length for bounded execution.

## Operating Instructions
### One-shot mode
```bash
python main.py "Your task here"
```

### Interactive mode
```bash
python main.py
```

### Provider selection
```bash
python main.py --provider openai --model gpt-4o "Task"
python main.py --provider google --model gemini-1.5-pro "Task"
```

## Validation and Error Handling
- Invalid or unknown model actions are rejected.
- LLM decision exceptions are logged and appended to history.
- Execution exceptions return structured failure messages.

## Limitations
- Real GUI automation requires a desktop environment.
- Accuracy depends on screenshot quality and model reliability.
- Long/complex tasks may require stronger prompts or higher step limits.

## Verification Checklist
- [ ] API key configured (`OPENAI_API_KEY` or `GOOGLE_API_KEY`)
- [ ] Dependencies installed
- [ ] CLI help displays
- [ ] Unit tests pass
- [ ] Desktop access available for end-to-end tasks

## Revision Notes
This guide was added to provide documentation in a formal “docs-style” format as requested.
