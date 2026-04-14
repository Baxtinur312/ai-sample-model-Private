from computer_agent.ai_brain import _parse_json_loose, _validate_action
from computer_agent.computer import ComputerController


def test_parse_json_loose_with_code_fence() -> None:
    data = _parse_json_loose("```json\n{\"rationale\":\"ok\",\"action\":{\"action\":\"wait\",\"seconds\":1}}\n```")
    assert data["action"]["action"] == "wait"


def test_validate_action_rejects_unknown() -> None:
    try:
        _validate_action({"action": {"action": "delete_everything"}})
        raise AssertionError("Expected validation error")
    except ValueError as exc:
        assert "Unsupported action" in str(exc)


def test_blocked_key_prevents_action() -> None:
    controller = ComputerController(blocked_keys=("enter",))
    result = controller.execute_action({"action": "press", "key": "enter"})
    assert result.ok is False
    assert "Blocked key" in result.message
