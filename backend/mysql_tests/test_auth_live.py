"""Synthetic fixtures inside the opt-in N03 test transaction only."""

import asyncio
import secrets
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from pydantic import SecretBytes
from sqlalchemy.orm import sessionmaker

from app.auth import AuthenticationFailed
from app.auth.identity import IdentityReader, Principal
from app.auth.passwords import Passwords
from app.auth.tokens import AccessTokens, Subject
from app.db.identity import Hospital, HospitalMembership, User

pytestmark = pytest.mark.mysql


@pytest.fixture
def account(conn):
    now = (datetime.now(UTC) - timedelta(seconds=2)).replace(microsecond=456789)
    times = dict(created_at=now, updated_at=now)
    uid, site, login = uuid4(), uuid4(), uuid4().hex
    policy = Passwords(19_456, 2)
    encoded = asyncio.run(policy.hash(secrets.token_urlsafe(24)))
    user_id = conn.execute(User.__table__.insert().values(
        public_id=uid, username_norm=login, account_role="HOSPITAL_USER",
        password_hash=encoded, credential_at=now, **times,
    )).lastrowid
    hospital_id = conn.execute(Hospital.__table__.insert().values(
        public_id=site, code_norm=uuid4().hex.upper(), display_name="Synthetic", **times,
    )).lastrowid
    conn.execute(HospitalMembership.__table__.insert().values(
        user_id=user_id, hospital_id=hospital_id, membership_state="ACTIVE", **times,
    ))
    reader = IdentityReader(sessionmaker(bind=conn, join_transaction_mode="create_savepoint"))
    return reader, Principal(uid, "HOSPITAL_USER", site), login, now


def test_real_rotation_precision_and_account_revocation(account, conn):
    reader, principal, login, rotation = account
    credential = reader.credential(login.upper())
    assert credential.identity.credential_at == rotation
    assert credential.identity.principal == principal
    uid = principal.user_id
    tick = timedelta(microseconds=1)
    with pytest.raises(AuthenticationFailed):
        reader.resolve(Subject(uid, 1, rotation - tick))
    assert reader.resolve(Subject(uid, 1, rotation)) == principal
    assert reader.resolve(Subject(uid, 1, rotation + tick)) == principal
    codec = AccessTokens(SecretBytes(secrets.token_bytes(32)), "HS256", "test", "test-api", 300)
    subject = codec.validate(codec.issue(uid, 1))
    assert reader.resolve(subject) == principal
    # Change only this uncommitted fixture to model an external revocation.
    conn.execute(User.__table__.update().where(User.public_id == uid).values(token_version=2))
    with pytest.raises(AuthenticationFailed):
        reader.resolve(subject)
    assert reader.resolve(codec.validate(codec.issue(uid, 2))) == principal


def test_real_site_change_fails_closed(account, conn):
    reader, principal, _, _ = account
    assert reader.current(principal.user_id).principal == principal
    conn.execute(Hospital.__table__.update().where(
        Hospital.public_id == principal.hospital_id,
    ).values(is_active=0))
    with pytest.raises(AuthenticationFailed):
        reader.current(principal.user_id)


def test_unknown_subject_releases_pooled_connection(db):
    with pytest.raises(AuthenticationFailed):
        IdentityReader(db.sessions).current(uuid4())
    assert db.engine.pool.checkedout() == 0
