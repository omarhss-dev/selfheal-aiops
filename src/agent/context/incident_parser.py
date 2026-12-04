"""Turn a raw SNS event carrying a CloudWatch alarm into an Incident."""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class IncidentType(StrEnum):
    CPU_HIGH = "cpu-high"
    SERVICE_DOWN = "service-down"
    HIGH_ERROR_RATE = "high-error-rate"


class InvalidEventError(ValueError):
    """The event is not a well-formed SNS alarm notification."""


class UnknownAlarmError(InvalidEventError):
    """The alarm is well-formed but is not one the agent knows how to handle."""


@dataclass(frozen=True)
class Incident:
    alarm_name: str
    type: IncidentType
    state: str  # "ALARM", "OK" or "INSUFFICIENT_DATA"
    reason: str
    changed_at: str
    region: str
    dimensions: dict[str, str]


def _incident_type(alarm_name: str) -> IncidentType:
    for incident_type in IncidentType:
        if alarm_name.endswith(incident_type.value):
            return incident_type
    raise UnknownAlarmError(f"Unknown alarm: {alarm_name!r}")


def parse_sns_event(event: dict[str, Any]) -> Incident:
    try:
        alarm = json.loads(event["Records"][0]["Sns"]["Message"])
        alarm_name = alarm["AlarmName"]
        state = alarm["NewStateValue"]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise InvalidEventError(f"Malformed SNS alarm event: {exc!r}") from exc

    trigger = alarm.get("Trigger", {})
    dimensions = {d["name"]: d["value"] for d in trigger.get("Dimensions", [])}

    return Incident(
        alarm_name=alarm_name,
        type=_incident_type(alarm_name),
        state=state,
        reason=alarm.get("NewStateReason", ""),
        changed_at=alarm.get("StateChangeTime", ""),
        region=alarm.get("Region", ""),
        dimensions=dimensions,
    )
