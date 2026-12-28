"""Ordered disposable MySQL checks. See database/docs/audit-ordinal.md."""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
import secrets
from threading import Event
from uuid import UUID, uuid4

from alembic import command
from alembic.config import Config
import pytest
import sqlalchemy as sa

from app.auth.passwords import Passwords
from app.db import metadata
from app.db.audit import (
    AuthEvent, MAX_ORDINAL, append_auth_event, counter, entries, events, reconstruct, uncovered,
)
from app.db.engine import HEAD
from app.db.identity import Hospital, HospitalMembership, User

ROOT = Path(__file__).resolve().parents[1]
VECTORS = json.loads((ROOT.parent / "docs/n05-c-c22-vectors.json").read_text("utf8"))["positive"]
ADMIN = UUID(VECTORS[1]["evidence"]["resource_id"])
SITE = UUID(VECTORS[0]["evidence"]["hospital_id"])
ACTOR = UUID(VECTORS[0]["evidence"]["actor_id"])
LOCK = "careledger_pro.admin_bootstrap.v1"
BATCH = metadata.tables["audit_checkpoints"]
NOW = datetime.now(UTC) - timedelta(seconds=1)


def state(db):
    return db.exec_driver_sql("SELECT last_ordinal, (SELECT COUNT(event_ordinal) FROM audit_events) "
                              "FROM audit_ordinal_allocator WHERE stream_id=1").one()


def mark(db, audit_id):
    batch = db.execute(BATCH.insert().values(
        public_id=uuid4(), batch_version=1, event_count=1,
        batch_digest=sha256(b"synthetic batch").digest(), created_at=NOW,
    )).lastrowid
    db.execute(entries.insert().values(checkpoint_id=batch, ordinal_no=0, audit_id=audit_id))


def fingerprints(db):
    result = []
    for table in (events, BATCH, entries):
        cols = [c for c in table.c if c.name not in ("event_ordinal", "is_legacy")]
        row = db.execute(sa.select(*cols)).one()
        result.append(sha256(repr(tuple(row)).encode()).hexdigest())
    return result


def migrate(engine):
    cfg = Config(str(ROOT / "alembic.ini"))
    with engine.connect() as db:
        cfg.attributes["connection"] = db
        command.upgrade(cfg, "0001_n02")
        assert len(sa.inspect(db).get_table_names()) == 24
        assert db.exec_driver_sql("SELECT version_num FROM alembic_version").scalar() == "0001_n02"
        old = db.execute(events.insert().values(
            public_id=uuid4(), schema_version=1, event_type="LEGACY", actor_kind="SYSTEM",
            outcome_code="TEST", occurred_at=NOW.replace(microsecond=123456),
            request_id=uuid4(), metadata_bytes=b'{"old":true}', event_digest=sha256(b"old").digest(),
        )).lastrowid
        mark(db, old)
        before = fingerprints(db)
        db.commit()
        with pytest.raises(RuntimeError, match="historical checkpoint"):
            command.upgrade(cfg, "head")
        db.rollback()
        cfg.attributes["synthetic_no_prior_ranges"] = True
        command.upgrade(cfg, "head")
        command.downgrade(cfg, "0001_n02")
        assert fingerprints(db) == before
        db.commit()
        command.upgrade(cfg, "head")
        command.upgrade(cfg, "head")
        assert db.exec_driver_sql("SELECT version_num FROM alembic_version").scalar() == HEAD
        assert set(sa.inspect(db).get_table_names()) == set(metadata.tables) | {"alembic_version"}
        assert fingerprints(db) == before
        assert db.exec_driver_sql("SELECT is_legacy, event_ordinal FROM audit_events").one() == (1, None)
        assert state(db) == (0, 0)
        print("O15 legacy, batch, membership fingerprints", *before)


def refusal(engine):
    cfg = Config(str(ROOT / "alembic.ini"))
    with engine.connect() as db:
        cfg.attributes["connection"] = db
        with pytest.raises(RuntimeError, match="Cannot discard"):
            command.downgrade(cfg, "0001_n02")
        db.rollback()
        assert db.exec_driver_sql("SELECT version_num FROM alembic_version").scalar() == HEAD
        assert state(db) == (4, 4)


@contextmanager
def denied(*codes):
    with pytest.raises(sa.exc.DBAPIError) as failure:
        yield
    assert failure.value.orig.args[0] in codes


def bootstrap(engine, encoded, event):
    with engine.connect() as db:
        assert db.scalar(sa.text("SELECT GET_LOCK(:name, 0)"), {"name": LOCK}) == 1
        db.commit()
        try:
            with db.begin():
                if db.scalar(sa.select(User.id).where(sa.or_(
                    User.account_role == "ADMIN", User.username_norm == "t2-admin"
                )).limit(1)):
                    return None
                db.execute(User.__table__.insert().values(
                    public_id=ADMIN, username_norm="t2-admin", account_role="ADMIN",
                    password_hash=encoded, credential_at=NOW, token_version=1, is_active=1,
                    state_version=1, created_at=NOW, updated_at=NOW,
                ))
                return append_auth_event(db, event)
        finally:
            assert db.scalar(sa.text("SELECT RELEASE_LOCK(:name)"), {"name": LOCK}) == 1


def first_admin(engines):
    secret = secrets.token_urlsafe(32)
    # Test-only fixture. No operational compromised-password assurance.
    assert secret not in {"synthetic-denied-password"}
    policy = Passwords()
    encoded = asyncio.run(policy.hash(secret))
    assert policy.matches_policy(encoded) and asyncio.run(policy.verify(secret, encoded))
    writer = engines["bootstrap"]
    with engines["test"].connect() as db:
        assert not db.exec_driver_sql("SELECT COUNT(*) FROM users").scalar()
        duplicate = db.scalar(sa.select(events.c.public_id))
        with denied(1062):
            bootstrap(writer, encoded, AuthEvent(duplicate, uuid4(), NOW, ADMIN, "SYSTEM"))
        assert not db.exec_driver_sql("SELECT COUNT(*) FROM users").scalar()
        assert state(db) == (0, 0)
        event = AuthEvent(uuid4(), uuid4(), NOW, ADMIN, "SYSTEM")
        evidence = bootstrap(writer, encoded, event)
        assert evidence.ordinal == 1 and state(db) == (1, 1)
        assert reconstruct(db, event.event_id) == evidence
        assert bootstrap(writer, encoded, replace(event, event_id=uuid4())) is None
        assert db.exec_driver_sql("SELECT account_role, is_active, token_version, state_version "
                                  "FROM users").one() == ("ADMIN", 1, 1, 1)
        assert db.scalar(sa.select(User.password_hash)) == encoded
        assert db.scalar(sa.text("SELECT IS_FREE_LOCK(:name)"), {"name": LOCK}) == 1
        assert state(db) == (1, 1)
    with engines["test"].begin() as db:
        common = dict(created_at=NOW, updated_at=NOW)
        uid = db.execute(User.__table__.insert().values(
            public_id=ACTOR, username_norm="t2-user", account_role="HOSPITAL_USER",
            password_hash="$argon2id$synthetic", credential_at=NOW, **common,
        )).lastrowid
        hid = db.execute(Hospital.__table__.insert().values(
            public_id=SITE, code_norm="T2SITE", display_name="Synthetic", **common,
        )).lastrowid
        db.execute(HospitalMembership.__table__.insert().values(
            user_id=uid, hospital_id=hid, membership_state="ACTIVE", **common,
        ))
    print("O01 bootstrap, audit failure rollback, duplicate refusal and release")


def logout(subject=ADMIN):
    return AuthEvent(uuid4(), uuid4(), datetime.now(UTC), subject,
                     "ADMIN" if subject == ADMIN else "HOSPITAL_USER",
                     None if subject == ADMIN else SITE)


def update(db, event, expected):
    row = db.execute(sa.select(User.id, User.account_role, User.credential_at, User.is_active,
                               User.token_version, User.state_version)
                     .where(User.public_id == event.subject).with_for_update()).one()
    assert row.is_active and row.account_role == event.actor_kind
    assert row.token_version == row.state_version == expected < 2**64 - 1
    membership = sa.select(HospitalMembership.hospital_id).where(HospitalMembership.user_id == row.id)
    if event.hospital:
        site = db.execute(sa.select(Hospital.id).where(
            Hospital.public_id == event.hospital, Hospital.is_active == 1
        ).with_for_update(read=True)).scalar_one()
        active = membership.where(HospitalMembership.membership_state == "ACTIVE")
        assert db.execute(active.with_for_update(read=True)).scalar_one() == site
    else:
        assert db.scalar(membership) is None
    assert db.execute(User.__table__.update().where(
        User.id == row.id, User.is_active == 1, User.token_version == expected,
        User.state_version == expected, User.credential_at == row.credential_at,
    ).values(token_version=expected + 1, state_version=expected + 1,
             updated_at=event.occurred_at)).rowcount == 1


def transition(db, subject):
    return db.execute(sa.select(User.token_version, User.state_version, User.updated_at,
                               User.credential_at).where(User.public_id == subject)).one()


def matches(db, event, evidence, prior):
    return (reconstruct(db, event.event_id) == evidence
            and transition(db, event.subject) == (prior + 1, prior + 1, event.occurred_at, NOW))


def atomic(engines):
    event = logout()
    with engines["review"].connect() as reader, engines["logout"].connect() as db:
        with db.begin():
            update(db, event, 1)
            proof = append_auth_event(db, event)
            assert proof.ordinal == 2
            assert transition(reader, ADMIN) == (1, 1, NOW, NOW)
            assert state(reader) == (1, 1)
        assert matches(reader, event, proof, 1)
        with pytest.raises(ValueError):
            with db.begin():
                update(db, event, 2)
                append_auth_event(db, replace(event, request_id=UUID(int=0)))
        with db.begin() as tx:
            pending = logout()
            update(db, pending, 2)
            assert append_auth_event(db, pending).ordinal == 3
            tx.rollback()
        with denied(1062):
            with db.begin():
                update(db, event, 2)
                append_auth_event(db, event)
        assert matches(reader, event, proof, 1) and state(reader) == (2, 2)
        assert reader.scalar(sa.select(events.c.id).where(events.c.public_id == pending.event_id)) is None
        print("O02 O08-O13 pre/post rollback, duplicate and exact transition")
    return event, proof


def contention(engines, previous):
    started = Event()
    first, second = logout(), logout(ACTOR)
    writer = engines["logout"]

    def competing():
        with writer.begin() as db:
            update(db, second, 1)
            # Prove actual allocator contention independent of scheduling delays.
            with denied(3572):
                db.exec_driver_sql("SELECT last_ordinal FROM audit_ordinal_allocator "
                                   "WHERE stream_id=1 FOR UPDATE NOWAIT")
            started.set()
            return append_auth_event(db, second)

    with ThreadPoolExecutor(max_workers=1) as pool:
        with writer.begin() as db:
            update(db, first, 2)
            a = append_auth_event(db, first)
            future = pool.submit(competing)
            if not started.wait(3):
                future.result(timeout=1)
                pytest.fail("Missing allocator contention")
            assert not future.done()
        b = future.result(timeout=4)
    with engines["review"].connect() as db:
        assert (a.ordinal, b.ordinal) == (3, 4) and state(db) == (4, 4)
        assert matches(db, first, a, 2) and matches(db, second, b, 1)
        assert not matches(db, *previous, 1)
    print("O06 O07 NOWAIT 3572, committed 3 then 4, earlier transition no longer current")


def boundaries(engines):
    for key in ("bootstrap", "logout"):
        with engines[key].connect() as db:
            for sql in ("INSERT INTO audit_events (is_legacy) VALUES (1)",
                        "SELECT event_digest FROM audit_events LIMIT 0",
                        "UPDATE audit_ordinal_allocator SET stream_id=1 WHERE FALSE"):
                with denied(1142, 1143):
                    db.exec_driver_sql(sql)
    with engines["test"].connect() as db:
        for value, code in [(1, 1062), (None, 3819), (0, 3819), (MAX_ORDINAL + 1, 3819)]:
            with denied(code):
                db.execute(events.insert().values(
                    public_id=uuid4(), schema_version=1, event_type="TEST", actor_kind="SYSTEM",
                    outcome_code="TEST", occurred_at=NOW.replace(microsecond=0),
                    request_id=uuid4(), metadata_bytes=b"{}", event_digest=bytes(32),
                    event_ordinal=value,
                ))
        with denied(3819):
            db.execute(counter.insert().values(stream_id=2, last_ordinal=0))
        with denied(3819):
            db.execute(counter.update().values(last_ordinal=MAX_ORDINAL + 1))
        for value, error in [(MAX_ORDINAL, OverflowError), (2, RuntimeError)]:
            db.execute(counter.update().values(last_ordinal=value))
            with pytest.raises(error):
                append_auth_event(db, logout())
            assert state(db) == (4, 4)
        db.execute(events.update().where(events.c.event_ordinal == 2).values(metadata_bytes=b"{}"))
        event_id = db.scalar(sa.select(events.c.public_id).where(events.c.event_ordinal == 2))
        with pytest.raises(ValueError):
            reconstruct(db, event_id)
        db.rollback()
    print("O03-O05 unique, positive, cutover, drift, overflow and tamper guards")


def vectors(engine):
    # Rollback-only codec exercise. Advance through the actual allocator, never
    # supply a fixture ordinal to the encoder or the reconstruction function.
    with engine.connect() as db:
        assert state(db) == (4, 4)
        for _ in range(36):
            append_auth_event(db, logout())
        for vector in VECTORS:
            doc = vector["evidence"]
            event = AuthEvent(UUID(doc["audit_event_id"]), UUID(doc["request_id"]),
                              datetime.fromisoformat(doc["occurred_at"]), UUID(doc["resource_id"]),
                              doc["actor_type"], UUID(doc["hospital_id"]) if doc["hospital_id"] else None)
            proof = append_auth_event(db, event)
            assert reconstruct(db, event.event_id) == proof
            assert proof.canonical == vector["cj1_utf8"].encode()
            assert proof.digest.hex() == vector["sha256_hex"]
            print("O14", vector["id"], proof.ordinal, len(proof.canonical), proof.digest.hex())
        db.rollback()
        assert state(db) == (4, 4)


def coverage(engine):
    with engine.begin() as db:
        assert uncovered(db) == [1, 2, 3, 4]
        key, public = db.execute(sa.select(events.c.id, events.c.public_id)
                                 .where(events.c.event_ordinal == 3)).one()
        before = reconstruct(db, public)
        mark(db, key)
    with engine.connect() as db:
        assert reconstruct(db, public) == before
        assert uncovered(db, 1) == [1]
        linked = db.exec_driver_sql(
            "SELECT e.event_ordinal, m.ordinal_no, b.event_count FROM audit_events e "
            "JOIN audit_checkpoint_entries m ON m.audit_id=e.id "
            "JOIN audit_checkpoints b ON b.id=m.checkpoint_id WHERE e.event_ordinal IS NOT NULL"
        ).all()
        assert linked == [(3, 0, 1)]
        all_positions = set(range(1, state(db)[0] + 1))
        assert uncovered(db) == sorted(all_positions - {x[0] for x in linked}) == [1, 2, 4]
    print("O16-O18 stable digest, linked 3, missing 1 2 4")


def run(engines):
    if not __debug__:
        raise RuntimeError("Assertions required")
    for key, engine in engines.items():
        with engine.connect() as db:
            identity = db.exec_driver_sql("SELECT DATABASE(), CURRENT_USER()").one()
            assert identity == ("careledger_pro_audit_t2", f"clp_t2_{key}@127.0.0.1")
    first_admin(engines)
    contention(engines, atomic(engines))
    boundaries(engines)
    vectors(engines["test"])
    coverage(engines["test"])
    refusal(engines["migrate"])
