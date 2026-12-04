"""Cooldown lock backed by a DynamoDB conditional write."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

import boto3
from botocore.exceptions import ClientError

if TYPE_CHECKING:
    from mypy_boto3_dynamodb import DynamoDBClient


class CooldownLock:
    """Table schema: simple partition key `lock_id` (S), attribute `expires_at` (N)."""

    def __init__(self, table_name: str, client: DynamoDBClient | None = None) -> None:
        self._table = table_name
        self._client = client or boto3.client("dynamodb")

    def acquire(self, lock_id: str, ttl_seconds: int, now: int | None = None) -> bool:
        """Return True if the lock was taken, False if still held by someone else."""
        now = int(time.time()) if now is None else now
        try:
            self._client.put_item(
                TableName=self._table,
                Item={
                    "lock_id": {"S": lock_id},
                    "expires_at": {"N": str(now + ttl_seconds)},
                },
                ConditionExpression="attribute_not_exists(lock_id) OR expires_at < :now",
                ExpressionAttributeValues={":now": {"N": str(now)}},
            )
        except ClientError as exc:
            if exc.response["Error"]["Code"] == "ConditionalCheckFailedException":
                return False
            raise
        return True
