"""Proposed C22 successful auth events only. No session, retry or commit ownership."""

from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
import json
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.engine import Connection

from .identity import Hospital, User
from .operations import AuditCheckpointEntry, AuditEvent, AuditOrdinalAllocator

MAX_ORDINAL = 9_007_199_254_740_991
events = AuditEvent.__table__
counter = AuditOrdinalAllocator.__table__
entries = AuditCheckpointEntry.__table__


def _uuid(value: UUID) -> str:
    if not isinstance(value, UUID) or value.version != 4:
        raise ValueError("UUIDv4 required")
    return str(value)


def _cj1(value: dict) -> bytes:
    # Only closed, ASCII-valued projections below. Never serialize arbitrary input.
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


@dataclass(frozen=True, slots=True)
class AuthEvent:
    event_id: UUID
    request_id: UUID
    occurred_at: datetime
    subject: UUID
    actor_kind: str
    hospital: UUID | None = None


@dataclass(frozen=True, slots=True)
class Evidence:
    ordinal: int
    canonical: bytes
    digest: bytes


def _projection(event: AuthEvent, ordinal: int):
    if type(ordinal) is not int or not 1 <= ordinal <= MAX_ORDINAL:
        raise ValueError("Invalid audit ordinal")
    role = event.actor_kind
    if type(role) is not str or role not in ("SYSTEM", "ADMIN", "HOSPITAL_USER", "HOSPITAL_SERVICE"):
        raise ValueError("Unsupported actor")
    if role.startswith("HOSPITAL_") != (event.hospital is not None):
        raise ValueError("Invalid hospital context")
    if event.occurred_at.utcoffset() is None:
        raise ValueError("Aware timestamp required")
    instant = event.occurred_at.astimezone(UTC)
    instant = instant.replace(microsecond=instant.microsecond // 1000 * 1000)
    bootstrap = role == "SYSTEM"
    subject = _uuid(event.subject)
    doc = dict(
        audit_event_id=_uuid(event.event_id), audit_schema_version=1, event_ordinal=ordinal,
        event_type="AUTH_ADMIN_BOOTSTRAP" if bootstrap else "AUTH_LOGOUT",
        actor_type=role, actor_id=None if bootstrap else subject,
        hospital_id=None if event.hospital is None else _uuid(event.hospital),
        resource_type="USER", resource_id=subject, outcome="SUCCESS",
        occurred_at=instant.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        request_id=_uuid(event.request_id), reason_code="INITIAL_SETUP" if bootstrap else "USER_REQUEST",
        metadata={} if bootstrap else {"initiator": "SELF", "scope": "ACCOUNT"},
    )
    canonical = _cj1(doc)
    digest = sha256(b"CLP/AUDIT/1\0" + canonical).digest()
    values = dict(
        public_id=event.event_id, schema_version=1, event_ordinal=ordinal,
        event_type=doc["event_type"], actor_kind=role, resource_kind="USER",
        resource_uuid=event.subject, outcome_code="SUCCESS", reason_code=doc["reason_code"],
        occurred_at=instant, request_id=event.request_id,
        metadata_bytes=_cj1(doc["metadata"]), event_digest=digest,
    )
    return Evidence(ordinal, canonical, digest), values


def append_auth_event(db: Connection, event: AuthEvent) -> Evidence:
    """Call last on an explicit READ COMMITTED unit with validated, locked parents."""
    try:
        if not db.in_transaction() or db.in_nested_transaction():
            raise RuntimeError("Outer business transaction required")
        if db.exec_driver_sql("SELECT @@autocommit, @@transaction_isolation, @@time_zone").one() != (
            0, "READ-COMMITTED", "+00:00"
        ):
            raise RuntimeError("Unsafe audit session")
        # Resolve the immutable IDs before taking the final stream lock.
        subject = db.execute(sa.select(User.id).where(User.public_id == event.subject)).scalar_one()
        links = {}
        if event.actor_kind != "SYSTEM":
            links["actor_id"] = subject
        if event.hospital is not None:
            links["hospital_id"] = db.execute(
                sa.select(Hospital.id).where(Hospital.public_id == event.hospital)
            ).scalar_one()

        stream = counter.c.stream_id == 1
        last = db.execute(sa.select(counter.c.last_ordinal).where(stream).with_for_update()).scalar_one()
        if last >= MAX_ORDINAL:
            raise OverflowError("Audit stream exhausted")
        high = db.scalar(sa.select(sa.func.max(events.c.event_ordinal)))
        if last != (high or 0):
            raise RuntimeError("Audit allocator drift")
        evidence, values = _projection(event, last + 1)
        if db.execute(events.insert().values(**values, **links)).rowcount != 1:
            raise RuntimeError("Audit insert failed")
        advance = counter.update().where(stream, counter.c.last_ordinal == last)
        if db.execute(advance.values(last_ordinal=evidence.ordinal)).rowcount != 1:
            raise RuntimeError("Audit allocator update failed")
        return evidence
    except BaseException:
        db.rollback()
        raise


def reconstruct(db: Connection, event_id: UUID) -> Evidence:
    """Rebuild from persisted fields only. Require exact bytes and FK mappings."""
    row = db.execute(
        sa.select(events, User.public_id.label("actor"), Hospital.public_id.label("hospital"))
        .select_from(events.outerjoin(User, events.c.actor_id == User.id)
                     .outerjoin(Hospital, events.c.hospital_id == Hospital.id))
        .where(events.c.public_id == event_id, events.c.is_legacy == 0)
    ).mappings().one()
    event = AuthEvent(event_id, row.request_id, row.occurred_at, row.resource_uuid,
                      row.actor_kind, row.hospital)
    evidence, expected = _projection(event, row.event_ordinal)
    actor = None if row.actor_kind == "SYSTEM" else event.subject
    if (row.actor != actor or (row.actor_id is None) != (actor is None)
            or (row.hospital_id is None) != (row.hospital is None)
            or any(row[key] != value for key, value in expected.items())):
        raise ValueError("Inconsistent audit evidence")
    return evidence


def uncovered(db: Connection, limit: int = 256) -> list[int]:
    """Candidate discovery only. No watermark or assumption of confirmation."""
    if type(limit) is not int or not 1 <= limit <= 256:
        raise ValueError("Invalid batch size")
    return list(db.scalars(
        sa.select(events.c.event_ordinal)
        .where(events.c.event_ordinal.is_not(None),
               ~sa.exists().where(entries.c.audit_id == events.c.id))
        .order_by(events.c.event_ordinal).limit(limit)
    ))
