"""Parse and validate the LLM diagnosis. The model output is untrusted."""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import Enum

MAX_REASONING_CHARS = 500


class Category(str, Enum):
    RESOURCE_EXHAUSTION = "resource_exhaustion"
    SERVICE_FAILURE = "service_failure"
    BAD_DEPLOYMENT = "bad_deployment"
    UNKNOWN = "unknown"


class Action(str, Enum):
    SCALE_OUT = "scale_out"
    RESTART_SERVICE = "restart_service"
    ROLLBACK_DEPLOYMENT = "rollback_deployment"
    NO_ACTION = "no_action"


class InvalidDiagnosisError(ValueError):
    """The model output does not match the expected diagnosis format."""


@dataclass(frozen=True)
class Diagnosis:
    category: Category
    action: Action
    confidence: float
    reasoning: str


def _extract_json(text: str) -> str:
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise InvalidDiagnosisError("No JSON object found in model output")
    return text[start : end + 1]


def parse_diagnosis(text: str) -> Diagnosis:
    try:
        data = json.loads(_extract_json(text))
    except json.JSONDecodeError as exc:
        raise InvalidDiagnosisError(f"Invalid JSON: {exc}") from exc

    try:
        category = Category(data["category"])
        action = Action(data["action"])
        confidence = data["confidence"]
        reasoning = data["reasoning"]
    except (KeyError, ValueError, TypeError) as exc:
        raise InvalidDiagnosisError(f"Invalid or missing field: {exc!r}") from exc

    if isinstance(confidence, bool) or not isinstance(confidence, int | float):
        raise InvalidDiagnosisError("confidence must be a number")
    if not 0.0 <= confidence <= 1.0:
        raise InvalidDiagnosisError("confidence must be between 0 and 1")
    if not isinstance(reasoning, str):
        raise InvalidDiagnosisError("reasoning must be a string")

    return Diagnosis(category, action, float(confidence), reasoning[:MAX_REASONING_CHARS])


def parse_diagnosis_or_fallback(text: str) -> Diagnosis:
    """Fail-safe: when in doubt, do nothing."""
    try:
        return parse_diagnosis(text)
    except InvalidDiagnosisError as exc:
        return Diagnosis(Category.UNKNOWN, Action.NO_ACTION, 0.0, f"Invalid model output: {exc}")
