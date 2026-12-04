"""Ask Claude (via Bedrock Converse) for a diagnosis. Never raises on model failure."""

from __future__ import annotations

from typing import TYPE_CHECKING

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from agent.ai.diagnosis import (
    Action,
    Category,
    Diagnosis,
    parse_diagnosis_or_fallback,
)
from agent.ai.prompts import SYSTEM_PROMPT, build_user_prompt
from agent.context.incident_parser import Incident

if TYPE_CHECKING:
    from mypy_boto3_bedrock_runtime import BedrockRuntimeClient


def _fallback(reason: str) -> Diagnosis:
    return Diagnosis(Category.UNKNOWN, Action.NO_ACTION, 0.0, reason)


class DiagnosisClient:
    def __init__(
        self,
        model_id: str,
        client: BedrockRuntimeClient | None = None,
        max_tokens: int = 512,
    ) -> None:
        self._model_id = model_id
        self._client = client or boto3.client("bedrock-runtime")
        self._max_tokens = max_tokens

    def diagnose(self, incident: Incident, context_text: str) -> Diagnosis:
        try:
            response = self._client.converse(
                modelId=self._model_id,
                system=[{"text": SYSTEM_PROMPT}],
                messages=[
                    {
                        "role": "user",
                        "content": [{"text": build_user_prompt(incident, context_text)}],
                    }
                ],
                inferenceConfig={"maxTokens": self._max_tokens, "temperature": 0.0},
            )
            text = response["output"]["message"]["content"][0]["text"]
        except (BotoCoreError, ClientError, KeyError, IndexError, TypeError) as exc:
            return _fallback(f"Bedrock call failed: {type(exc).__name__}")
        return parse_diagnosis_or_fallback(text)
