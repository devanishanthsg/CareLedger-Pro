"""Only synthetic fixtures. Committed cases use fresh identities on every run."""

import json
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from uuid import uuid4

import pytest
import sqlalchemy as sa

from app.db import metadata
from app.db.identity import User

pytestmark = pytest.mark.mysql
T = metadata.tables
NOW = datetime(2026, 1, 2, 3, 4, 5, 123456, UTC)
TIMES = dict(created_at=NOW, updated_at=NOW)
DIGEST = sha256(b"synthetic").digest()
ARTIFACT = dict(artifact_ref="synthetic", artifact_hash=DIGEST, artifact_bytes=114)


def add(c, table, **values):
    return c.execute(T[table].insert().values(**values)).lastrowid


@contextmanager
def rejected(code):
    with pytest.raises(sa.exc.DBAPIError) as exc:
        yield
    # MySQL may withhold the parent identifiers and return the generic FK code.
    assert exc.value.orig.args[0] in ((1216, 1452) if code == 1452 else (code,))


def principal():
    return dict(public_id=uuid4(), username_norm=uuid4().hex, account_role="ADMIN",
                password_hash="$argon2id$synthetic", credential_at=NOW, **TIMES)


def hospital(c, **values):
    data = dict(public_id=uuid4(), code_norm=uuid4().hex.upper(), display_name="Fixture", **TIMES)
    return add(c, "hospitals", **(data | values))


def session_data(c):
    owner = add(c, "users", **principal())
    profile = add(c, "training_profiles", public_id=uuid4(), approved_by=owner, approved_at=NOW,
                  feature_hash=DIGEST, config_hash=DIGEST, task_code="DIABETES", model_family="test",
                  feature_ref="synthetic", config_ref="synthetic", feature_version="1", format_version="CLM1")
    return dict(public_id=uuid4(), creator_id=owner, profile_id=profile,
                round_target=1, required_count=3, session_state="CREATED", **TIMES)


def model(c, session, version=0, producer=None, **changes):
    values = dict(public_id=uuid4(), session_id=session, model_version=version,
                  producing_round_id=producer, model_state="CANDIDATE",
                  verification_state="UNCHECKED", **ARTIFACT, **TIMES)
    return add(c, "global_models", **(values | changes))


def start(c):
    data = session_data(c)
    session = add(c, "training_sessions", **data)
    model(c, session)
    values = dict(public_id=uuid4(), session_id=session, round_no=1, base_version=0,
                  deadline_at=NOW, round_state="COLLECTING_UPDATES", **TIMES)
    number = add(c, "training_rounds", **values)
    sites = [hospital(c) for _ in range(3)]
    for index, site in enumerate(sites, 1):
        add(c, "session_hospitals", session_id=session, hospital_id=site, slot_no=index, enrolled_at=NOW)
        add(c, "round_participants", round_id=number, hospital_id=site, session_id=session,
            participant_state="ELIGIBLE", **TIMES)
    return data["creator_id"], session, values, number, sites


def contribution(c, actor, number, site, **changes):
    data = dict(public_id=uuid4(), submission_id=uuid4(), round_id=number, hospital_id=site,
                submitted_by=actor, sample_count=1, fingerprint=DIGEST, accepted_at=NOW, **ARTIFACT)
    return add(c, "model_updates", **(data | changes))


def test_identity_and_membership(conn):
    data = principal()
    actor = add(conn, "users", **data)
    with rejected(1062):
        add(conn, "users", **(data | dict(public_id=uuid4())))
    with rejected(3819):
        add(conn, "users", **(principal() | dict(username_norm="Mixed")))
    uid = uuid4()
    first = hospital(conn, public_id=uid, code_norm="SITE")
    with rejected(1062):
        hospital(conn, code_norm="SITE")
    with rejected(1062):
        hospital(conn, public_id=uid)
    with rejected(3819):
        hospital(conn, code_norm="site")
    for user, site in [(0, first), (actor, 0)]:
        with rejected(1452):
            add(conn, "hospital_memberships", user_id=user, hospital_id=site,
                membership_state="ACTIVE", **TIMES)
    add(conn, "hospital_memberships", user_id=actor, hospital_id=first, membership_state="ACTIVE", **TIMES)
    with rejected(1062):
        add(conn, "hospital_memberships", user_id=actor, hospital_id=hospital(conn),
            membership_state="ACTIVE", **TIMES)


@pytest.mark.parametrize("target,count,error", [
    (0, 3, 3819), (1, 3, None), (50, 3, None), (51, 3, None), (100, 3, None),
    (101, 3, 3819), (None, 3, 1048), (1, 2, 3819), (1, 4, 3819),
])
def test_session_bounds(conn, target, count, error):
    values = session_data(conn) | dict(round_target=target, required_count=count)
    if error:
        with rejected(error):
            add(conn, "training_sessions", **values)
    else:
        assert add(conn, "training_sessions", **values) > 0


def test_roster_and_lineage(conn):
    _, session, data, number, sites = start(conn)
    other = add(conn, "training_sessions", **session_data(conn))
    outside = hospital(conn)
    add(conn, "session_hospitals", session_id=other, hospital_id=outside, slot_no=1, enrolled_at=NOW)
    with rejected(1062):
        add(conn, "session_hospitals", session_id=session, hospital_id=sites[0], slot_no=2, enrolled_at=NOW)
    with rejected(3819):
        add(conn, "session_hospitals", session_id=session, hospital_id=outside, slot_no=4, enrolled_at=NOW)
    for sid in (session, other):
        with rejected(1452):
            add(conn, "round_participants", round_id=number, hospital_id=outside,
                session_id=sid, participant_state="ELIGIBLE", **TIMES)
    for changes, code in [
        ({}, 1062), (dict(round_no=2), 3819), (dict(round_no=2, base_version=1), 1452),
        (dict(attempt_no=2, accepted_count=2, round_state="FROZEN"), 3819),
    ]:
        with rejected(code):
            add(conn, "training_rounds", **(data | dict(public_id=uuid4()) | changes))
    for version, producer, code in [(0, number, 3819), (1, None, 3819), (1, number, 1452)]:
        with rejected(code):
            model(conn, other, version, producer)
    model(conn, other)
    with rejected(1062):
        model(conn, other)
    model(conn, session, 1, number)
    with rejected(1062):
        model(conn, session, 2, number)
    sessions = T["training_sessions"]
    change = sessions.update().where(sessions.c.id == session).values(session_state="BLOCKED")
    for fields in [dict(resume_state="ACTIVE"), dict(reason_code="X")]:
        with rejected(3819):
            conn.execute(change.values(**fields))
    guarded = change.where(sessions.c.state_version == 1).values(
        state_version=2, resume_state="ACTIVE", reason_code="X")
    assert conn.execute(guarded).rowcount == 1
    assert conn.execute(guarded).rowcount == 0


def test_contributions_and_frozen_membership(conn):
    actor, session, _, number, sites = start(conn)
    for size in (0, 16385):
        with rejected(3819):
            contribution(conn, actor, number, sites[0], artifact_bytes=size)
        with rejected(3819):
            model(conn, session, 1, number, artifact_bytes=size)
    for count in (0, 10000001):
        with rejected(3819):
            contribution(conn, actor, number, sites[0], sample_count=count)
    key = uuid4()
    first = contribution(conn, actor, number, sites[0], submission_id=key,
                         artifact_bytes=16384, sample_count=10000000)
    with rejected(1062):
        contribution(conn, actor, number, sites[0])
    with rejected(1062):
        contribution(conn, actor, number, sites[1], submission_id=key)
    second = contribution(conn, actor, number, sites[1])
    third = contribution(conn, actor, number, sites[2])
    entry = dict(round_id=number, manifest_version=1, manifest_hash=DIGEST, manifest_ref="test",
                 tree_root=DIGEST, bound_root=DIGEST, frozen_at=NOW)
    with rejected(3819):
        add(conn, "round_manifests", entry_count=2, **entry)
    add(conn, "round_manifests", **entry)
    with rejected(1062):
        add(conn, "round_manifests", **entry)
    actor2, _, _, r2, sites2 = start(conn)
    foreign = contribution(conn, actor2, r2, sites2[0])
    with rejected(1452):
        add(conn, "round_manifest_entries", round_id=number, update_id=foreign, leaf_position=0, leaf_digest=DIGEST)
    proof = dict(update_id=first, proof_version=1, path_bytes=b"x" * 33, created_at=NOW)
    with rejected(1452):
        add(conn, "merkle_proofs", **proof)
    for index, row in enumerate([first, second, third]):
        add(conn, "round_manifest_entries", round_id=number, update_id=row, leaf_position=index, leaf_digest=DIGEST)
        if not index:
            with rejected(1062):
                add(conn, "round_manifest_entries", round_id=number, update_id=row, leaf_position=1, leaf_digest=DIGEST)
    add(conn, "merkle_proofs", **proof)
    with rejected(1142):
        conn.execute(T["model_updates"].delete().where(T["model_updates"].c.id == first))


def checkpoint(c):
    return add(c, "audit_checkpoints", public_id=uuid4(), batch_version=1,
               event_count=1, batch_digest=DIGEST, created_at=NOW)


def intent(c, chain, key, payload=b"fixture"):
    add(c, "outbox_events", chain_id=chain, event_id=key, checkpoint_id=checkpoint(c),
        event_type="AUDIT_CHECKPOINT_COMMITTED", payload_bytes=payload,
        payload_digest=sha256(payload).digest(), work_state="PENDING", next_attempt_at=NOW, **TIMES)


def test_signer_and_envelope(conn):
    chain = uuid4().hex
    signer = dict(chain_id=chain, signer_id="site", last_confirmed=0, pending_sequence=1,
                  recovery_state="RESERVED", updated_at=NOW)
    maximum = 2**53 - 1
    for invalid in ("", "é", "a" * 65):
        with rejected(1406 if len(invalid) > 64 else 3819):
            add(conn, "blockchain_signers", **(signer | dict(signer_id=invalid)))
    for sequence in (0, 2, maximum + 1):
        with rejected(3819):
            add(conn, "blockchain_signers", **(signer | dict(pending_sequence=sequence)))
    add(conn, "blockchain_signers", **(signer | dict(signer_id="A" * 64,
                                                    last_confirmed=maximum - 1, pending_sequence=maximum)))
    first, second = uuid4(), uuid4()
    for name, key in [("site", first), ("SITE", second)]:
        add(conn, "blockchain_signers", **(signer | dict(signer_id=name)))
        intent(conn, chain, key)
    with rejected(1062):
        intent(conn, chain, first, b"different")

    tx = T["blockchain_transactions"]
    reserved = dict(chain_id=chain, event_id=first, signer_id="site", signer_sequence=1,
                    submission_state="RESERVED", **TIMES)
    for sequence in (0, maximum + 1):
        with rejected(3819):
            add(conn, tx.name, **(reserved | dict(signer_sequence=sequence)))
    add(conn, tx.name, **reserved)
    with rejected(1062):
        add(conn, tx.name, **(reserved | dict(event_id=second)))
    add(conn, tx.name, **(reserved | dict(event_id=second, signer_id="SITE")))
    signed = tx.update().where(tx.c.chain_id == chain).values(
        submission_state="SIGNED", signed_bytes=b"x" * 4096, transaction_hash=DIGEST)
    one = signed.where(tx.c.event_id == first)
    with rejected(1406):
        conn.execute(one.values(signed_bytes=b"x" * 4097))
    conn.execute(one)
    with rejected(1062):
        conn.execute(signed.where(tx.c.event_id == second))
    with rejected(3819):
        conn.execute(one.values(submission_state="CONFIRMED", application_code=0))
    assert conn.scalar(sa.select(tx.c.signed_bytes).where(tx.c.event_id == first)) == b"x" * 4096


def test_audit_encoding_and_retention(conn):
    # Raw codec probe inside a rollback-only fixture. Committed rows use the allocator.
    stamp = NOW.replace(microsecond=123000)
    data = dict(public_id=uuid4(), schema_version=1, event_type="TEST", actor_kind="SYSTEM",
                event_ordinal=9007199254740991, outcome_code="TEST", occurred_at=stamp, request_id=uuid4(),
                metadata_bytes=b'{"synthetic":true}', event_digest=DIGEST)
    for invalid in [dict(public_id=b"short"), dict(event_digest=b"short")]:
        with pytest.raises(sa.exc.StatementError) as exc:
            add(conn, "audit_events", **(data | invalid))
        assert isinstance(exc.value.orig, ValueError)
    event = add(conn, "audit_events", **data)
    audit = T["audit_events"]
    row = conn.execute(sa.select(audit).where(audit.c.id == event)).one()
    assert (row.public_id, row.event_digest, row.occurred_at) == (data["public_id"], DIGEST, stamp)
    assert json.loads(row.metadata_bytes) == {"synthetic": True}
    raw = conn.execute(sa.text("SELECT public_id, event_digest, JSON_EXTRACT(CONVERT(metadata_bytes "
                               "USING utf8mb4), '$.synthetic') FROM audit_events WHERE id=:id"),
                       {"id": event}).one()
    assert tuple(raw) == (row.public_id.bytes, DIGEST, "true")
    add(conn, "audit_checkpoint_entries", checkpoint_id=checkpoint(conn), ordinal_no=0, audit_id=event)
    with rejected(1062):
        add(conn, "audit_checkpoint_entries", checkpoint_id=checkpoint(conn), ordinal_no=0, audit_id=event)
    with rejected(1142):
        conn.execute(audit.delete().where(audit.c.id == event))
    assert conn.scalar(sa.select(audit.c.event_digest).where(audit.c.id == event)) == DIGEST


def test_metrics(conn):
    data = session_data(conn)
    run = dict(public_id=uuid4(), profile_id=data["profile_id"], evaluation_scope="CENTRALIZED_RESEARCH",
               dataset_ref="synthetic", split_ref="test", experiment_hash=DIGEST, random_seed=1,
               sample_count=1, provenance_ref="test", evaluated_at=NOW, import_hash=DIGEST)
    with rejected(3819):
        add(conn, "evaluation_runs", **run)
    key = add(conn, "evaluation_runs", external_model_hash=DIGEST, **run)
    fields = dict(run_id=key, metric_code="test", metric_value=0, unit_code="unit")
    metrics = T["evaluation_metrics"]
    with rejected(1062), conn.begin_nested():
        add(conn, metrics.name, **fields)
        add(conn, metrics.name, **fields)
    query = sa.select(metrics.c.metric_value).where(metrics.c.run_id == key).order_by(metrics.c.metric_code)
    assert not conn.execute(query).all()
    add(conn, metrics.name, **fields)
    with rejected(3819):
        add(conn, metrics.name, **(fields | dict(metric_code="undefined", metric_value=None)))
    add(conn, metrics.name, **(fields | dict(metric_code="undefined", metric_value=None, undefined_reason="EMPTY")))
    for invalid in (float("nan"), float("inf")):
        with pytest.raises(sa.exc.ProgrammingError) as exc:
            add(conn, metrics.name, **(fields | dict(metric_code="invalid", metric_value=invalid)))
        assert "MySQL" in str(exc.value.orig)
    assert conn.execute(query).scalars().all() == [0, None]


@pytest.mark.parametrize("constraint", [True, False])
def test_failed_unit_rolls_back(db, constraint):
    data = principal()
    uid = uuid4()
    with pytest.raises(sa.exc.IntegrityError if constraint else RuntimeError):
        with db.transaction() as session:
            add(session, "users", **data)
            hospital(session, public_id=uid)
            if constraint:
                add(session, "users", **data)
            raise RuntimeError("injected")
    assert db.engine.pool.checkedout() == 0
    with pytest.raises(sa.exc.InvalidRequestError):
        session.execute(sa.select(User))
    with db.transaction() as check:
        assert check.scalar(sa.select(User).where(User.public_id == data["public_id"])) is None
        sites = T["hospitals"]
        assert check.scalar(sa.select(sites.c.id).where(sites.c.public_id == uid)) is None


def test_persisted_receipt_after_reconnect(db):
    user = User(**principal())
    key = uuid4()
    with db.transaction() as session:
        original = session.scalar(sa.text("SELECT CONNECTION_ID()"))
        session.add(user)
        session.flush()
        receipt = dict(principal_id=user.id, operation_code="TEST", command_key=key,
                       fingerprint=DIGEST, resource_kind="USER", resource_uuid=user.public_id,
                       outcome_code="TEST", http_status=201, created_at=NOW, completed_at=NOW)
        add(session, "idempotency_records", **receipt)
    db.dispose()
    with db.transaction() as fresh:
        assert original != fresh.scalar(sa.text("SELECT CONNECTION_ID()"))
        assert fresh.get(User, user.id).username_norm == user.username_norm
        table = T["idempotency_records"]
        result = fresh.execute(sa.select(table).where(table.c.command_key == key)).mappings().one()
        assert dict(result) == receipt | {"result_version": None}
    with rejected(1062), db.transaction() as conflict:
        add(conflict, table.name, **(receipt | dict(fingerprint=bytes(32))))
    with db.engine.connect() as conn:
        conn.invalidate()
        assert conn.scalar(sa.text("SELECT CONNECTION_ID()")) != original
    assert db.ready()


def job(c, operation):
    return add(c, "background_jobs", public_id=uuid4(), operation_key=operation, job_type="TEST",
               target_kind="ROUND", target_uuid=uuid4(), work_state="PENDING", next_attempt_at=NOW, **TIMES)


def test_concurrent_duplicate_and_skip_locked(db):
    operation = sha256(uuid4().bytes).digest()
    jobs = T["background_jobs"]
    with db.engine.connect() as a, db.engine.connect() as b:
        first = job(a, operation)
        second = job(a, sha256(uuid4().bytes).digest())
        assert a.scalar(sa.text("SELECT CONNECTION_ID()")) != b.scalar(sa.text("SELECT CONNECTION_ID()"))
        assert b.scalar(sa.text("SELECT @@innodb_lock_wait_timeout")) == 2
        with rejected(1205):
            job(b, operation)
        b.rollback()
        a.commit()
        with rejected(1062):
            job(b, operation)
        b.rollback()
        lock = sa.select(jobs.c.id).where(jobs.c.id.in_([first, second])).order_by(jobs.c.id).limit(1)
        assert a.scalar(lock.with_for_update()) == first
        assert b.scalar(lock.with_for_update(skip_locked=True)) == second
        b.rollback()
        a.commit()
        assert b.scalar(lock.with_for_update(skip_locked=True)) == first


@pytest.mark.parametrize("is_job", [True, False])
def test_expired_lease_single_winner_and_fencing(db, is_job):
    stale, winner = uuid4(), uuid4()
    with db.engine.begin() as seed:
        if is_job:
            table = T["background_jobs"]
            key = table.c.id == job(seed, sha256(uuid4().bytes).digest())
        else:
            table = T["outbox_events"]
            chain, event = uuid4().hex, uuid4()
            intent(seed, chain, event)
            key = sa.and_(table.c.chain_id == chain, table.c.event_id == event)
        now = seed.scalar(sa.text("SELECT UTC_TIMESTAMP(6)")).replace(tzinfo=UTC)
        change = table.update().where(key)
        seed.execute(change.values(work_state="CLAIMED", lease_owner=stale,
                                   lease_generation=1, lease_until=now - timedelta(seconds=5)))
    fields = table.c
    clock = sa.func.utc_timestamp(6)
    claim = change.where(fields.work_state == "CLAIMED", fields.lease_until < clock).values(
        lease_owner=winner, lease_generation=fields.lease_generation + 1,
        lease_until=now + timedelta(minutes=1))
    complete = change.where(fields.lease_until > clock, fields.work_state == "CLAIMED").values(
        work_state="RETRY_PENDING", lease_owner=None, lease_until=None)
    with db.engine.connect() as a, db.engine.connect() as b:
        assert b.execute(complete.where(fields.lease_owner == stale, fields.lease_generation == 1)).rowcount == 0
        b.rollback()
        assert a.execute(claim).rowcount == 1
        assert b.scalar(sa.select(fields.lease_owner).where(key).with_for_update(skip_locked=True)) is None
        a.commit()
        assert b.execute(claim.values(lease_owner=uuid4())).rowcount == 0
        for owner, generation in [(stale, 2), (winner, 1), (stale, 1)]:
            assert b.execute(complete.where(fields.lease_owner == owner,
                                            fields.lease_generation == generation)).rowcount == 0
        assert b.execute(complete.where(fields.lease_owner == winner, fields.lease_generation == 2)).rowcount == 1
        b.commit()


def test_parallel_final_slot_and_single_frozen_set(db):
    """Interleave two claimants, including a retry after the first commit."""
    rounds, updates = T["training_rounds"], T["model_updates"]
    sites = T["hospitals"]
    key = uuid4()
    with db.engine.begin() as seed:
        actor, _, _, number, hospitals = start(seed)
        for site in reversed(hospitals[:2]):
            contribution(seed, actor, number, site)
        seed.execute(rounds.update().where(rounds.c.id == number).values(accepted_count=2))

    gate = sa.select(rounds.c.accepted_count).where(rounds.c.id == number)
    listing = (sa.select(updates.c.id, sites.c.public_id).join(sites, sites.c.id == updates.c.hospital_id)
               .where(updates.c.round_id == number).order_by(sites.c.public_id))
    operation = sha256(key.bytes).digest()
    with db.engine.connect() as a, db.engine.connect() as b:
        assert a.scalar(gate.with_for_update()) == 2
        assert b.scalar(gate.with_for_update(skip_locked=True)) is None
        last = contribution(a, actor, number, hospitals[2], submission_id=key)
        ordered = a.execute(listing).all()
        assert len(ordered) == 3
        assert [str(site) for _, site in ordered] == sorted(str(site) for _, site in ordered)
        digest = sha256(b"".join(site.bytes for _, site in ordered)).digest()
        add(a, "round_manifests", round_id=number, manifest_version=1, manifest_hash=digest,
            manifest_ref="synthetic", tree_root=DIGEST, bound_root=DIGEST, frozen_at=NOW)
        for index, (uid, site) in enumerate(ordered):
            add(a, "round_manifest_entries", round_id=number, update_id=uid,
                leaf_position=index, leaf_digest=sha256(site.bytes).digest())
        job(a, operation)
        a.execute(rounds.update().where(rounds.c.id == number).values(accepted_count=3, round_state="FROZEN"))
        a.commit()
        assert b.scalar(gate.with_for_update()) == 3
        with rejected(1062):
            contribution(b, actor, number, hospitals[2], submission_id=key)
        with rejected(1062):
            job(b, operation)
        b.rollback()
    db.dispose()
    with db.engine.connect() as fresh:
        assert fresh.execute(listing).all() == ordered
        assert fresh.execute(sa.select(updates.c.id).where(
            updates.c.round_id == number, updates.c.submission_id == key)).scalar_one() == last
        manifest = T["round_manifests"]
        assert fresh.scalar(sa.select(manifest.c.manifest_hash).where(manifest.c.round_id == number)) == digest
        jobs = T["background_jobs"]
        assert fresh.execute(sa.select(jobs.c.id).where(jobs.c.operation_key == operation)).scalar_one()


def test_signer_one_pending_sequence(db):
    signers = T["blockchain_signers"]
    chain = uuid4().hex
    with db.engine.begin() as c:
        add(c, signers.name, chain_id=chain, signer_id="synthetic", last_confirmed=0,
            recovery_state="READY", updated_at=NOW)
    claim = signers.update().where(
        signers.c.chain_id == chain, signers.c.signer_id == "synthetic",
        signers.c.recovery_state == "READY", signers.c.pending_sequence.is_(None),
    ).values(recovery_state="RESERVED", pending_sequence=signers.c.last_confirmed + 1)
    with db.engine.connect() as a, db.engine.connect() as b:
        assert a.execute(claim).rowcount == 1
        assert b.scalar(sa.select(signers.c.last_confirmed).where(
            signers.c.chain_id == chain).with_for_update(skip_locked=True)) is None
        a.commit()
        assert b.execute(claim).rowcount == 0
        assert b.scalar(sa.select(signers.c.pending_sequence).where(signers.c.chain_id == chain)) == 1


def test_runtime_cannot_delete_test_evidence(runtime, db):
    from app.db.audit import AuthEvent, append_auth_event
    from app.db.audit_release import CLEAN
    from app.db.engine import Database

    schema = db.engine.url.database
    assert schema == CLEAN
    with db.engine.begin() as seed:
        actor, _, _, number, sites = start(seed)
        item = contribution(seed, actor, number, sites[0])
        subject = seed.scalar(sa.select(User.public_id).where(User.id == actor))
        event = AuthEvent(uuid4(), uuid4(), NOW, subject, "ADMIN")
        append_auth_event(seed, event)
        audit = seed.scalar(sa.select(T["audit_events"].c.id).where(
            T["audit_events"].c.public_id == event.event_id))
    database = Database(runtime)
    try:
        with database.engine.connect() as c, db.engine.connect() as check:
            for name, row in [("model_updates", item), ("audit_events", audit)]:
                with rejected(1142):
                    c.execute(sa.text(f"DELETE FROM `{schema}`.`{name}` WHERE id=:id"), {"id": row})
                assert check.scalar(sa.select(T[name].c.id).where(T[name].c.id == row)) == row
    finally:
        database.dispose()
