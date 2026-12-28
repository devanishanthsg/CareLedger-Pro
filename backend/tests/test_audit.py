"""Proposed C22 bytes. The shared vectors are independent, fixed expectations."""

from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from uuid import UUID

import pytest

from app.db.audit import AuthEvent, MAX_ORDINAL, _projection

VECTORS = json.loads((Path(__file__).resolve().parents[2] /
                      "docs/n05-c-c22-vectors.json").read_text("utf8"))["positive"]


def event(doc):
    return AuthEvent(UUID(doc["audit_event_id"]), UUID(doc["request_id"]),
                     datetime.fromisoformat(doc["occurred_at"]), UUID(doc["resource_id"]),
                     doc["actor_type"], UUID(doc["hospital_id"]) if doc["hospital_id"] else None)


@pytest.mark.parametrize("vector", VECTORS, ids=lambda v: v["id"])
def test_fixed_bytes(vector):
    doc = vector["evidence"]
    original = event(doc)
    local = original.occurred_at.astimezone(timezone(timedelta(hours=5, minutes=30)))
    for candidate in (original, replace(original, occurred_at=local + timedelta(microseconds=999))):
        evidence, _ = _projection(candidate, doc["event_ordinal"])
        assert evidence.canonical == vector["cj1_utf8"].encode()
        assert (b"CLP/AUDIT/1\0" + evidence.canonical).hex() == vector["preimage_hex"]
        assert evidence.digest.hex() == vector["sha256_hex"]


@pytest.mark.parametrize("ordinal", [0, -1, True, 1.0, MAX_ORDINAL + 1])
def test_invalid_ordinal(ordinal):
    with pytest.raises(ValueError):
        _projection(event(VECTORS[0]["evidence"]), ordinal)


@pytest.mark.parametrize("fields", [
    dict(actor_kind="UNKNOWN"), dict(hospital=None), dict(actor_kind="ADMIN"),
    dict(event_id=UUID(int=0)), dict(occurred_at=datetime(2030, 1, 1)),
])
def test_invalid_event(fields):
    with pytest.raises(ValueError):
        _projection(replace(event(VECTORS[0]["evidence"]), **fields), 1)
