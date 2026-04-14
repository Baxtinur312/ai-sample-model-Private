"""LLM integration for deciding the next computer action."""

from __future__ import annotations

import json
import re
from typing import Any

from .config import AgentConfig

SYSTEM_PROMPT = """You are a computer-use agent.

You receive:
1) user_goal (string)
2) screenshot (base64 PNG)
3) recent_history (list of short strings)

Your job:
- Decide ONE next action that moves toward the goal safely.
- Return STRICT JSON only (no markdown).

Allowed action formats:
{\"rationale\":\"...\", \"action\":{\"action\":\"move_mouse\",\"x\":100,\"y\":200,\"duration\":0.2}}
{\"rationale\":\"...\", \"action\":{\"action\":\"click\",\"button\":\"left\",\"clicks\":1}}
{\"rationale\":\"...\", \"action\":{\"action\":\"type\",\"text\":\"hello\",\"interval\":0.02}}
{\"rationale\":\"...\", \"action\":{\"action\":\"press\",\"key\":\"enter\"}}
{\"rationale\":\"...\", \"action\":{\"action\":\"hotkey\",\"keys\":[\"ctrl\",\"l\"]}}
{\"rationale\":\"...\", \"action\":{\"action\":\"open_app\",\"name\":\"notepad\"}}
{\"rationale\":\"...\", \"action\":{\"action\":\"wait\",\"seconds\":1.0}}
{\"rationale\":\"...\", \"action\":{\"action\":\"done\"}}

Rules:
- Be conservative and safe.
- Prefer small reversible steps.
- If uncertain, use wait or a harmless click.
- Never output anything except valid JSON with keys: rationale, action.
"""

ALLOWED_ACTIONS = {"move_mouse", "click", "type", "press", "hotkey", "open_app", "wait", "done"}


class AIBrain:
    def __init__(self, config: AgentConfig) -> None:
        self.config = config

    def decide(self, goal: str, screenshot_b64: str, history: list[str]) -> dict[str, Any]:
        provider = self.config.provider.lower()
        if provider == "openai":
            out = self._decide_openai(goal, screenshot_b64, history)
        elif provider in {"google", "gemini"}:
            out = self._decide_google(goal, screenshot_b64, history)
        else:
            raise ValueError(f"Unsupported provider: {provider}")
        return _validate_action(out)

    def _decide_openai(self, goal: str, screenshot_b64: str, history: list[str]) -> dict[str, Any]:
        from openai import OpenAI

        client = OpenAI()
        history_text = "\n".join(history[-10:])
        response = client.chat.completions.create(
            model=self.config.model,
            temperature=self.config.temperature,
            max_tokens=self.config.max_output_tokens,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                f"user_goal: {goal}\n"
                                f"recent_history:\n{history_text}\n"
                                "Return JSON only with keys rationale and action."
                            ),
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{screenshot_b64}"},
                        },
                    ],
                },
            ],
        )
        return _parse_json_loose(response.choices[0].message.content or "")

    def _decide_google(self, goal: str, screenshot_b64: str, history: list[str]) -> dict[str, Any]:
        import base64

        import google.generativeai as genai

        model = genai.GenerativeModel(self.config.model or "gemini-1.5-pro")
        history_text = "\n".join(history[-10:])
        prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"user_goal: {goal}\n"
            f"recent_history:\n{history_text}\n"
            "Return JSON only with keys rationale and action."
        )
        image_bytes = base64.b64decode(screenshot_b64)
        response = model.generate_content([prompt, {"mime_type": "image/png", "data": image_bytes}])
        return _parse_json_loose(response.text or "")


def _parse_json_loose(text: str) -> dict[str, Any]:
    payload = text.strip()
    payload = payload.removeprefix("```json").removeprefix("```").removesuffix("```").strip()

    try:
        return json.loads(payload)
    except json.JSONDecodeError:
        match = re.search(r"\{[\s\S]*\}", payload)
        if not match:
            raise ValueError("Model did not return JSON") from None
        return json.loads(match.group(0))


def _validate_action(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("Model output must be a JSON object")
    if "action" not in data or not isinstance(data["action"], dict):
        raise ValueError("Model output missing action object")

    action_name = str(data["action"].get("action", "")).lower()
    if action_name not in ALLOWED_ACTIONS:
        raise ValueError(f"Unsupported action from model: {action_name}")

    data.setdefault("rationale", "")
    return data
