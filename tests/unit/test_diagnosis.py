import json

import pytest

from agent.ai.diagnosis import (
    MAX_REASONING_CHARS,
    Action,
    Category,
    InvalidDiagnosisError,
    parse_diagnosis,
    parse_diagnosis_or_fallback,
)


def payload(**overrides):
    data = {
        "category": "service_failure",
        "action": "restart_service",
        "confidence": 0.9,
        "reasoning": "nginx is down",
    }
    data.update(overrides)
    return json.dumps(data)


def payload_without(key):
    data = json.loads(payload())
    data.pop(key)
    return json.dumps(data)


def test_parses_valid_response():
    diagnosis = parse_diagnosis(payload())
    assert diagnosis.category is Category.SERVICE_FAILURE
    assert diagnosis.action is Action.RESTART_SERVICE
    assert diagnosis.confidence == 0.9


def test_tolerates_markdown_fence():
    assert parse_diagnosis(f"```json\n{payload()}\n```").action is Action.RESTART_SERVICE


def test_tolerates_text_around_json():
    assert parse_diagnosis(f"Here is my analysis: {payload()} Hope it helps.").confidence == 0.9


@pytest.mark.parametrize(
    "text",
    [
        payload(category="coffee"),
        payload(action="delete_all"),
        payload(confidence=1.5),
        payload(confidence=-0.1),
        payload(confidence="0.9"),
        payload(confidence=True),
        payload_without("reasoning"),
        "not json at all",
        "[1, 2]",
        "",
    ],
)
def test_rejects_invalid_output(text):
    with pytest.raises(InvalidDiagnosisError):
        parse_diagnosis(text)


def test_fallback_on_invalid_output():
    diagnosis = parse_diagnosis_or_fallback(payload(action="delete_all"))
    assert diagnosis.action is Action.NO_ACTION
    assert diagnosis.confidence == 0.0


def test_fallback_passes_valid_output_through():
    assert parse_diagnosis_or_fallback(payload()).action is Action.RESTART_SERVICE


def test_reasoning_is_truncated():
    diagnosis = parse_diagnosis(payload(reasoning="x" * 10_000))
    assert len(diagnosis.reasoning) == MAX_REASONING_CHARS
