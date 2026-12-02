from botocore.exceptions import ClientError

from agent.ai.bedrock_client import DiagnosisClient
from agent.ai.diagnosis import Action
from agent.context.incident_parser import Incident, IncidentType

VALID = (
    '{"category": "service_failure", "action": "restart_service", '
    '"confidence": 0.9, "reasoning": "nginx is down"}'
)


class FakeBedrock:
    def __init__(self, text=None, error=None, response=None):
        self.text, self.error, self.response = text, error, response
        self.calls = []

    def converse(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        if self.response is not None:
            return self.response
        return {"output": {"message": {"content": [{"text": self.text}]}}}


def make_incident():
    return Incident(
        alarm_name="selfheal-dev-service-down",
        type=IncidentType.SERVICE_DOWN,
        state="ALARM",
        reason="Threshold Crossed",
        changed_at="",
        region="eu-west-3",
        dimensions={},
    )


def test_returns_parsed_diagnosis():
    client = DiagnosisClient("model-x", client=FakeBedrock(text=VALID))
    assert client.diagnose(make_incident(), "logs").action is Action.RESTART_SERVICE


def test_call_parameters():
    fake = FakeBedrock(text=VALID)
    DiagnosisClient("model-x", client=fake, max_tokens=256).diagnose(make_incident(), "logs")
    call = fake.calls[0]
    assert call["modelId"] == "model-x"
    assert call["inferenceConfig"] == {"maxTokens": 256, "temperature": 0.0}
    assert "untrusted" in call["system"][0]["text"]


def test_bedrock_error_falls_back_to_no_action():
    error = ClientError({"Error": {"Code": "ThrottlingException", "Message": "slow"}}, "Converse")
    client = DiagnosisClient("model-x", client=FakeBedrock(error=error))
    diagnosis = client.diagnose(make_incident(), "logs")
    assert diagnosis.action is Action.NO_ACTION
    assert diagnosis.confidence == 0.0


def test_invalid_model_output_falls_back_to_no_action():
    client = DiagnosisClient("model-x", client=FakeBedrock(text="I think you should reboot"))
    assert client.diagnose(make_incident(), "logs").action is Action.NO_ACTION


def test_malformed_response_falls_back_to_no_action():
    client = DiagnosisClient("model-x", client=FakeBedrock(response={"output": {}}))
    assert client.diagnose(make_incident(), "logs").action is Action.NO_ACTION
