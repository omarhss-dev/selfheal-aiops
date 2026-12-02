import json

import pytest

from agent.context.incident_parser import (
    IncidentType,
    InvalidEventError,
    UnknownAlarmError,
    parse_sns_event,
)


def make_event(alarm_name="selfheal-dev-cpu-high", state="ALARM", **extra):
    alarm = {
        "AlarmName": alarm_name,
        "NewStateValue": state,
        "NewStateReason": "Threshold Crossed",
        "StateChangeTime": "2026-12-02T17:00:00.000+0000",
        "Region": "EU (Paris)",
        "Trigger": {
            "Dimensions": [{"name": "AutoScalingGroupName", "value": "selfheal-dev-asg"}]
        },
        **extra,
    }
    return {"Records": [{"Sns": {"Message": json.dumps(alarm)}}]}


@pytest.mark.parametrize(
    ("alarm_name", "expected"),
    [
        ("selfheal-dev-cpu-high", IncidentType.CPU_HIGH),
        ("selfheal-dev-service-down", IncidentType.SERVICE_DOWN),
        ("selfheal-dev-high-error-rate", IncidentType.HIGH_ERROR_RATE),
    ],
)
def test_maps_alarm_name_to_incident_type(alarm_name, expected):
    assert parse_sns_event(make_event(alarm_name)).type is expected


def test_extracts_fields_and_dimensions():
    incident = parse_sns_event(make_event())
    assert incident.state == "ALARM"
    assert incident.reason == "Threshold Crossed"
    assert incident.dimensions == {"AutoScalingGroupName": "selfheal-dev-asg"}


def test_keeps_ok_state_for_the_caller_to_decide():
    assert parse_sns_event(make_event(state="OK")).state == "OK"


def test_metric_math_alarm_without_dimensions():
    event = make_event("selfheal-dev-high-error-rate", Trigger={"Metrics": []})
    assert parse_sns_event(event).dimensions == {}


def test_rejects_unknown_alarm():
    with pytest.raises(UnknownAlarmError):
        parse_sns_event(make_event("selfheal-dev-disk-full"))


@pytest.mark.parametrize(
    "event",
    [
        {},
        {"Records": []},
        {"Records": [{"Sns": {"Message": "not json"}}]},
        {"Records": [{"Sns": {"Message": "{}"}}]},
    ],
)
def test_rejects_malformed_events(event):
    with pytest.raises(InvalidEventError):
        parse_sns_event(event)
