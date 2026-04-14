"""Local computer interaction helpers."""

from __future__ import annotations

import base64
import platform
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class ActionResult:
    ok: bool
    message: str


class ComputerController:
    def __init__(self, blocked_keys: tuple[str, ...] = ()) -> None:
        self.blocked_keys = {k.lower() for k in blocked_keys}
        self._pyautogui = None

    def _gui(self):
        if self._pyautogui is None:
            import pyautogui

            pyautogui.FAILSAFE = True
            pyautogui.PAUSE = 0.2
            self._pyautogui = pyautogui
        return self._pyautogui

    def capture_screenshot(self, output_path: str) -> str:
        path = Path(output_path)
        image = self._gui().screenshot()
        image.save(path)
        return str(path)

    def screenshot_base64(self, output_path: str) -> str:
        path = self.capture_screenshot(output_path)
        return base64.b64encode(Path(path).read_bytes()).decode("utf-8")

    def execute_action(self, action: dict) -> ActionResult:
        kind = str(action.get("action", "")).lower().strip()

        try:
            if kind == "move_mouse":
                pyautogui = self._gui()
                pyautogui.moveTo(int(action["x"]), int(action["y"]), duration=float(action.get("duration", 0.2)))
                return ActionResult(True, "Mouse moved")

            if kind == "click":
                pyautogui = self._gui()
                button = str(action.get("button", "left"))
                clicks = int(action.get("clicks", 1))
                pyautogui.click(button=button, clicks=clicks)
                return ActionResult(True, f"Clicked {button}")

            if kind == "type":
                pyautogui = self._gui()
                pyautogui.write(str(action.get("text", "")), interval=float(action.get("interval", 0.02)))
                return ActionResult(True, "Typed text")

            if kind == "press":
                key = str(action.get("key", "")).lower()
                if key in self.blocked_keys:
                    return ActionResult(False, f"Blocked key: {key}")
                pyautogui = self._gui()
                pyautogui.press(key)
                return ActionResult(True, f"Pressed {key}")

            if kind == "hotkey":
                keys = [str(k).lower() for k in action.get("keys", [])]
                blocked = [k for k in keys if k in self.blocked_keys]
                if blocked:
                    return ActionResult(False, f"Blocked hotkey part(s): {', '.join(blocked)}")
                pyautogui = self._gui()
                pyautogui.hotkey(*keys)
                return ActionResult(True, f"Hotkey: {keys}")

            if kind == "wait":
                time.sleep(float(action.get("seconds", 1.0)))
                return ActionResult(True, "Waited")

            if kind == "open_app":
                return self._open_app(str(action.get("name", "")))

            if kind == "done":
                return ActionResult(True, "DONE")

            return ActionResult(False, f"Unknown action: {kind}")
        except Exception as exc:  # noqa: BLE001
            return ActionResult(False, f"Action failed ({kind}): {exc}")

    def _open_app(self, name: str) -> ActionResult:
        if not name:
            return ActionResult(False, "No app name provided")

        system = platform.system().lower()
        try:
            if system == "windows":
                subprocess.Popen(["cmd", "/c", "start", "", name], shell=True)
            elif system == "darwin":
                subprocess.Popen(["open", "-a", name])
            else:
                subprocess.Popen([name])
            return ActionResult(True, f"Opened app: {name}")
        except Exception as exc:  # noqa: BLE001
            return ActionResult(False, f"Failed to open app '{name}': {exc}")
