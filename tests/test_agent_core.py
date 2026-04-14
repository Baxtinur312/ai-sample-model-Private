import pytest

from computer_agent.ai_brain import _parse_json_loose, _validate_action
from computer_agent.computer import ComputerController


# ── _parse_json_loose ──────────────────────────────────────

def test_parse_json_loose_with_code_fence() -> None:
    data = _parse_json_loose('```json\n{"rationale":"ok","action":{"action":"wait","seconds":1}}\n```')
    assert data["action"]["action"] == "wait"


def test_parse_json_loose_plain_json() -> None:
    data = _parse_json_loose('{"rationale":"r","action":{"action":"done"}}')
    assert data["action"]["action"] == "done"


def test_parse_json_loose_with_preamble() -> None:
    data = _parse_json_loose('Sure!\n{"rationale":"r","action":{"action":"wait","seconds":2}}')
    assert data["action"]["action"] == "wait"


def test_parse_json_loose_raises_on_no_json() -> None:
    with pytest.raises(ValueError, match="Model did not return JSON"):
        _parse_json_loose("This is not JSON at all.")


# ── _validate_action ───────────────────────────────────────

def test_validate_action_rejects_unknown() -> None:
    with pytest.raises(ValueError, match="Unsupported action"):
        _validate_action({"action": {"action": "delete_everything"}})


def test_validate_action_accepts_all_allowed() -> None:
    for name in ["move_mouse", "click", "type", "press", "hotkey", "open_app", "wait", "done"]:
        result = _validate_action({"rationale": "test", "action": {"action": name}})
        assert result["action"]["action"] == name


def test_validate_action_sets_default_rationale() -> None:
    result = _validate_action({"action": {"action": "done"}})
    assert result["rationale"] == ""


def test_validate_action_raises_when_action_not_dict() -> None:
    with pytest.raises(ValueError, match="missing action object"):
        _validate_action({"action": "not_a_dict"})


def test_validate_action_raises_when_not_dict() -> None:
    with pytest.raises(ValueError, match="must be a JSON object"):
        _validate_action("string input")


def test_validate_action_case_insensitive() -> None:
    result = _validate_action({"action": {"action": "WAIT"}})
    assert result["action"]["action"] == "WAIT"


# ── ComputerController ─────────────────────────────────────

def test_blocked_key_prevents_press() -> None:
    controller = ComputerController(blocked_keys=("enter",))
    result = controller.execute_action({"action": "press", "key": "enter"})
    assert result.ok is False
    assert "Blocked key" in result.message


def test_blocked_key_case_insensitive_press() -> None:
    controller = ComputerController(blocked_keys=("ENTER",))
    result = controller.execute_action({"action": "press", "key": "enter"})
    assert result.ok is False


def test_blocked_hotkey_prevents_hotkey() -> None:
    controller = ComputerController(blocked_keys=("alt",))
    result = controller.execute_action({"action": "hotkey", "keys": ["alt", "f4"]})
    assert result.ok is False
    assert "Blocked hotkey" in result.message


def test_non_blocked_key_does_not_call_gui() -> None:
    controller = ComputerController(blocked_keys=("win",))
    result = controller.execute_action({"action": "press", "key": "enter"})
    assert "Blocked key" not in result.message


def test_unknown_action_returns_failure() -> None:
    controller = ComputerController()
    result = controller.execute_action({"action": "fly_away"})
    assert result.ok is False
    assert "Unknown action" in result.message


def test_done_action_returns_ok() -> None:
    controller = ComputerController()
    result = controller.execute_action({"action": "done"})
    assert result.ok is True
    assert result.message == "DONE"


def test_open_app_empty_name_returns_failure() -> None:
    controller = ComputerController()
    result = controller.execute_action({"action": "open_app", "name": ""})
    assert result.ok is False
    assert "No app name" in result.message


def test_wait_action_does_not_call_gui(monkeypatch) -> None:
    import time

    monkeypatch.setattr(time, "sleep", lambda _: None)
    controller = ComputerController()
    result = controller.execute_action({"action": "wait", "seconds": 0.01})
    assert result.ok is True
    assert result.message == "Waited"
