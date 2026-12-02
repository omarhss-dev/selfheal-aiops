import pytest

from agent.cooldown.lock_manager import CooldownLock

TABLE = "cooldown-locks"


@pytest.fixture
def lock(dynamodb):
    dynamodb.create_table(
        TableName=TABLE,
        KeySchema=[{"AttributeName": "lock_id", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "lock_id", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )
    return CooldownLock(TABLE, client=dynamodb)


def test_first_acquire_succeeds(lock):
    assert lock.acquire("cpu-high", 600, now=1000) is True


def test_second_acquire_within_ttl_is_refused(lock):
    lock.acquire("cpu-high", 600, now=1000)
    assert lock.acquire("cpu-high", 600, now=1100) is False


def test_acquire_after_expiry_succeeds_even_if_item_still_exists(lock):
    # DynamoDB TTL deletes lazily (up to hours): the expiry must be checked explicitly.
    lock.acquire("cpu-high", 600, now=1000)
    assert lock.acquire("cpu-high", 600, now=1601) is True


def test_different_locks_are_independent(lock):
    lock.acquire("cpu-high", 600, now=1000)
    assert lock.acquire("service-down", 300, now=1000) is True


def test_v1_composite_key_does_not_lock(dynamodb):
    """Reproduces the v1 bug: with a composite key, attribute_not_exists(lock_id)
    only checks the row with the SAME full key, so every write succeeds."""
    dynamodb.create_table(
        TableName="v1-locks",
        KeySchema=[
            {"AttributeName": "lock_id", "KeyType": "HASH"},
            {"AttributeName": "created_at", "KeyType": "RANGE"},
        ],
        AttributeDefinitions=[
            {"AttributeName": "lock_id", "AttributeType": "S"},
            {"AttributeName": "created_at", "AttributeType": "N"},
        ],
        BillingMode="PAY_PER_REQUEST",
    )

    def v1_acquire(created_at):
        dynamodb.put_item(
            TableName="v1-locks",
            Item={"lock_id": {"S": "cpu-high"}, "created_at": {"N": str(created_at)}},
            ConditionExpression="attribute_not_exists(lock_id)",
        )

    v1_acquire(1000)
    v1_acquire(1001)  # should have been refused, but succeeds: the lock is useless
    items = dynamodb.scan(TableName="v1-locks")["Items"]
    assert len(items) == 2
