"""Final decision: the LLM recommends, this deterministic code decides."""

from __future__ import annotations

from dataclasses import dataclass

from agent.ai.diagnosis import Action, Diagnosis
from agent.context.incident_parser import Incident, IncidentType

MIN_CONFIDENCE = 0.5

# One allowed action per alarm. Anything not listed here is refused (fail closed).
ALLOWED_ACTIONS: dict[IncidentType, frozenset[Action]] = {
    IncidentType.CPU_HIGH: frozenset({Action.SCALE_OUT}),
    IncidentType.SERVICE_DOWN: frozenset({Action.RESTART_SERVICE}),
    IncidentType.HIGH_ERROR_RATE: frozenset({Action.ROLLBACK_DEPLOYMENT}),
}


@dataclass(frozen=True)
class Decision:
    action: Action
    reason: str


def _refuse(reason: str) -> Decision:
    return Decision(Action.NO_ACTION, reason)


def decide(
    incident: Incident, diagnosis: Diagnosis, min_confidence: float = MIN_CONFIDENCE
) -> Decision:
    if incident.state != "ALARM":
        return _refuse(f"Alarm state is {incident.state}, nothing to do")
    if diagnosis.action is Action.NO_ACTION:
        return _refuse("Model recommends no action")
    if diagnosis.confidence < min_confidence:
        return _refuse(f"Confidence {diagnosis.confidence} is below {min_confidence}")
    if diagnosis.action not in ALLOWED_ACTIONS.get(incident.type, frozenset()):
        return _refuse(f"{diagnosis.action.value} is not allowed for {incident.type.value}")
    return Decision(diagnosis.action, "Approved")
