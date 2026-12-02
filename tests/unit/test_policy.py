import pytest

from agent.ai.diagnosis import Action, Category, Diagnosis
from agent.context.incident_parser import Incident, IncidentType
from agent.policy import ALLOWED_ACTIONS, MIN_CONFIDENCE, decide


def make_incident(incident_type, state="ALARM"):
    return Incident(
        alarm_name=f"selfheal-dev-{incident_type.value}",
        type=incident_type,
        state=state,
        reason="",
        changed_at="",
        region="eu-west-3",
        dimensions={},
    )


def make_diagnosis(action, confidence=0.9):
    return Diagnosis(Category.UNKNOWN, action, confidence, "test")


@pytest.mark.parametrize(
    ("incident_type", "action"),
    [
        (IncidentType.CPU_HIGH, Action.SCALE_OUT),
        (IncidentType.SERVICE_DOWN, Action.RESTART_SERVICE),
        (IncidentType.HIGH_ERROR_RATE, Action.ROLLBACK_DEPLOYMENT),
    ],
)
def test_approves_the_action_allowed_for_the_alarm(incident_type, action):
    decision = decide(make_incident(incident_type), make_diagnosis(action))
    assert decision.action is action


@pytest.mark.parametrize(
    ("incident_type", "action"),
    [
        (IncidentType.CPU_HIGH, Action.ROLLBACK_DEPLOYMENT),
        (IncidentType.CPU_HIGH, Action.RESTART_SERVICE),
        (IncidentType.SERVICE_DOWN, Action.SCALE_OUT),
        (IncidentType.SERVICE_DOWN, Action.ROLLBACK_DEPLOYMENT),
        (IncidentType.HIGH_ERROR_RATE, Action.SCALE_OUT),
        (IncidentType.HIGH_ERROR_RATE, Action.RESTART_SERVICE),
    ],
)
def test_refuses_an_action_not_allowed_for_the_alarm(incident_type, action):
    decision = decide(make_incident(incident_type), make_diagnosis(action))
    assert decision.action is Action.NO_ACTION
    assert "not allowed" in decision.reason


def test_refuses_low_confidence():
    decision = decide(
        make_incident(IncidentType.CPU_HIGH), make_diagnosis(Action.SCALE_OUT, 0.49)
    )
    assert decision.action is Action.NO_ACTION


def test_accepts_confidence_exactly_at_threshold():
    decision = decide(
        make_incident(IncidentType.CPU_HIGH),
        make_diagnosis(Action.SCALE_OUT, MIN_CONFIDENCE),
    )
    assert decision.action is Action.SCALE_OUT


def test_no_action_recommendation_stays_no_action():
    decision = decide(make_incident(IncidentType.CPU_HIGH), make_diagnosis(Action.NO_ACTION))
    assert decision.action is Action.NO_ACTION


def test_ignores_alarm_that_returned_to_ok():
    decision = decide(
        make_incident(IncidentType.CPU_HIGH, state="OK"), make_diagnosis(Action.SCALE_OUT)
    )
    assert decision.action is Action.NO_ACTION


def test_every_incident_type_has_a_policy():
    assert set(ALLOWED_ACTIONS) == set(IncidentType)
