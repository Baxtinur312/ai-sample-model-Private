"""Configuration for the computer-use AI agent."""

from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass(slots=True)
class AgentConfig:
    """Runtime settings for the agent."""

    provider: str = "openai"
    model: str = "gpt-4o"
    max_steps: int = 50
    safe_mode: bool = True
    blocked_keys: tuple[str, ...] = ("win", "command", "alt+f4")
    screenshot_path: str = "agent_latest_screenshot.png"
    temperature: float = 0.1
    max_output_tokens: int = 400
    app_open_requires_confirmation: bool = True
    extra_rules: list[str] = field(default_factory=list)

    @classmethod
    def from_env(cls) -> "AgentConfig":
        provider = os.getenv("AGENT_PROVIDER", "openai").strip().lower()
        model = os.getenv("AGENT_MODEL", "gpt-4o").strip()
        max_steps = int(os.getenv("AGENT_MAX_STEPS", "50"))
        safe_mode = os.getenv("AGENT_SAFE_MODE", "1").strip() not in {"0", "false", "False"}
        return cls(provider=provider, model=model, max_steps=max_steps, safe_mode=safe_mode)


def get_api_key(provider: str) -> str:
    provider = provider.lower()
    if provider == "openai":
        return os.getenv("OPENAI_API_KEY", "")
    if provider in {"google", "gemini"}:
        return os.getenv("GOOGLE_API_KEY", "")
    return ""
