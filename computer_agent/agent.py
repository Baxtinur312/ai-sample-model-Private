"""Main screenshot->decide->act loop."""

from __future__ import annotations

from dataclasses import dataclass, field

from .ai_brain import AIBrain
from .computer import ActionResult, ComputerController
from .config import AgentConfig


@dataclass
class LoopState:
    goal: str
    step: int = 0
    history: list[str] = field(default_factory=list)


class ComputerUseAgent:
    def __init__(self, config: AgentConfig) -> None:
        self.config = config
        self.brain = AIBrain(config)
        self.computer = ComputerController(blocked_keys=config.blocked_keys)

    def run(self, goal: str) -> None:
        state = LoopState(goal=goal)

        for step in range(1, self.config.max_steps + 1):
            state.step = step
            screenshot_b64 = self.computer.screenshot_base64(self.config.screenshot_path)

            try:
                decision = self.brain.decide(goal, screenshot_b64, state.history)
            except Exception as exc:  # noqa: BLE001
                msg = f"LLM decision error: {exc}"
                print(msg)
                state.history.append(msg)
                continue

            rationale = str(decision.get("rationale", ""))
            action = decision["action"]

            print(f"\n[Step {step}/{self.config.max_steps}] {rationale}")
            print(f"Action: {action}")

            if self._requires_confirmation(action):
                answer = input("Safe mode: run this action? [y/N]: ").strip().lower()
                if answer not in {"y", "yes"}:
                    msg = "Skipped by user in safe mode"
                    print(msg)
                    state.history.append(msg)
                    continue

            result: ActionResult = self.computer.execute_action(action)
            entry = f"step={step} action={action} ok={result.ok} msg={result.message}"
            state.history.append(entry)
            print(result.message)

            if action.get("action") == "done":
                print("Agent marked task as complete.")
                return

        print(f"Stopped after max_steps={self.config.max_steps}.")

    def _requires_confirmation(self, action: dict) -> bool:
        if not self.config.safe_mode:
            return False
        name = str(action.get("action", "")).lower()
        return name == "open_app" and self.config.app_open_requires_confirmation
