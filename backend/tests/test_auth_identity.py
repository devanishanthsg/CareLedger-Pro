import secrets
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from pydantic import SecretBytes
from sqlalchemy.exc import SQLAlchemyError

from app.auth import AuthenticationFailed, AuthenticationUnavailable
from app.auth.identity import Authentication, IdentityReader, Principal, normalize_login
from app.auth.passwords import Passwords
from app.auth.tokens import AccessTokens

pytestmark = pytest.mark.anyio


@pytest.fixture
def row():
    return SimpleNamespace(
        public_id=uuid4(), username_norm=uuid4().hex, account_role="ADMIN",
        credential_at=datetime.now(UTC) - timedelta(minutes=1), token_version=1, is_active=1,
        user_id=None, membership_state=None, site=None, site_active=None, state_version=1,
        membership_version=None, site_version=None,
    )


@pytest.fixture
def sessions(row):
    factory = MagicMock()
    factory.return_value.__enter__.return_value.execute.return_value.one_or_none.return_value = row
    return factory


@pytest.fixture
async def service(sessions):
    policy = Passwords(19_456, 2)
    dummy = await policy.hash(secrets.token_urlsafe(24))
    codec = AccessTokens(SecretBytes(secrets.token_bytes(32)), "HS256", "test", "test-api", 300)
    return Authentication(IdentityReader(sessions), policy, codec, dummy)


async def test_login_and_current_identity_are_separate_reads(service, sessions, row, caplog):
    value = secrets.token_urlsafe(24)
    row.password_hash = await service.passwords.hash(value)
    token = await service.sign_in(row.username_norm.upper(), value)
    principal = await service.authenticate(token)
    assert principal == Principal(row.public_id, "ADMIN", None)
    assert sessions.call_count == 3
    assert sessions.return_value.__exit__.call_count == 3
    calls = sessions.return_value.__enter__.return_value.execute.call_args_list
    assert all(call.args[0].is_select for call in calls)
    assert ["password_hash" in call.args[0].selected_columns.keys() for call in calls] == [
        True, False, False,
    ]
    assert not sessions.return_value.__enter__.return_value.commit.called
    rendered = repr(service) + repr(principal) + repr(service.reader.credential(row.username_norm))
    for sensitive in (value, token, row.password_hash, service.dummy_hash, row.username_norm):
        assert sensitive not in caplog.text and sensitive not in rendered


@pytest.mark.parametrize("value", ["", None, b"x", "a b", "x" * 65, "a\n", "ß", " a", "a "])
async def test_bad_login(value):
    with pytest.raises(AuthenticationFailed):
        normalize_login(value)
    assert normalize_login("Z" * 64) == "z" * 64


@pytest.mark.parametrize("case", ["wrong", "missing", "disabled", "malformed"])
async def test_generic_denial_includes_one_verification(case, service, sessions, row, monkeypatch, caplog):
    row.password_hash = await service.passwords.hash(secrets.token_urlsafe(24))
    attempt = secrets.token_urlsafe(24)
    if case == "missing":
        sessions.return_value.__enter__.return_value.execute.return_value.one_or_none.return_value = None
    elif case == "disabled":
        row.is_active = 0
    elif case == "malformed":
        row.password_hash = row.password_hash[:-1]
    verify = AsyncMock(wraps=service.passwords.verify)
    monkeypatch.setattr(Passwords, "verify", verify)
    with pytest.raises(AuthenticationFailed) as denial:
        await service.sign_in(row.username_norm, attempt)
    verify.assert_awaited_once_with(attempt, row.password_hash if case == "wrong" else service.dummy_hash)
    assert not str(denial.value)
    assert all(v not in caplog.text for v in (attempt, row.password_hash, row.username_norm))


async def test_dummy_cost_must_match(service):
    with pytest.raises(ValueError):
        replace(service, passwords=Passwords())
    with pytest.raises(AuthenticationFailed):
        replace(service, dummy_hash="")


@pytest.mark.parametrize("field", ["token_version", "state_version", "credential_at", "username_norm"])
async def test_change_while_hashing_denies_issue(service, row, sessions, field):
    value = secrets.token_urlsafe(24)
    row.password_hash = await service.passwords.hash(value)
    updated = SimpleNamespace(**vars(row))
    setattr(updated, field, {
        "token_version": 2, "state_version": 2,
        "credential_at": row.credential_at + timedelta(microseconds=1), "username_norm": uuid4().hex,
    }[field])
    sessions.return_value.__enter__.return_value.execute.return_value.one_or_none.side_effect = [
        row, updated,
    ]
    with pytest.raises(AuthenticationFailed):
        await service.sign_in(row.username_norm, value)
    assert sessions.call_count == 2


@pytest.mark.parametrize("change", [
    {"is_active": 0}, {"user_id": 1}, {"account_role": "UNKNOWN"}, {"token_version": 0},
    {"token_version": 2}, {"username_norm": "UPPER"}, {"public_id": uuid4()},
    {"credential_at": None}, {"credential_at": datetime(2025, 1, 1)},
    {"credential_at": datetime.now(UTC) + timedelta(days=1)},
])
async def test_invalid_current_identity(service, row, change):
    token = service.tokens.issue(row.public_id, 1)
    vars(row).update(change)
    with pytest.raises(AuthenticationFailed):
        await service.authenticate(token)


@pytest.mark.parametrize("role", ["HOSPITAL_USER", "HOSPITAL_SERVICE"])
async def test_hospital_affiliation_checked_on_each_call(service, row, role):
    row.account_role = role
    token = service.tokens.issue(row.public_id, 1)
    with pytest.raises(AuthenticationFailed):
        await service.authenticate(token)
    row.site, row.site_active, row.user_id = uuid4(), 1, 1
    row.membership_state = "ACTIVE"
    row.membership_version = row.site_version = 1
    assert await service.authenticate(token) == Principal(row.public_id, role, row.site)
    for state in ("SUSPENDED", "REVOKED", "UNKNOWN"):
        row.membership_state = state
        with pytest.raises(AuthenticationFailed):
            await service.authenticate(token)
    row.membership_state = "ACTIVE"
    row.site_active = 0
    with pytest.raises(AuthenticationFailed):
        await service.authenticate(token)


async def test_unknown_subject_and_unavailable_database(service, sessions, row, caplog):
    token = service.tokens.issue(row.public_id, 1)
    with pytest.raises(AuthenticationFailed):
        await service.authenticate(token[:-1])
    sessions.assert_not_called()
    execute = sessions.return_value.__enter__.return_value.execute
    execute.return_value.one_or_none.return_value = None
    with pytest.raises(AuthenticationFailed):
        await service.authenticate(token)
    execute.side_effect = SQLAlchemyError(token)
    with pytest.raises(AuthenticationUnavailable) as failure:
        await service.authenticate(token)
    with pytest.raises(AuthenticationUnavailable):
        await service.sign_in(row.username_norm, secrets.token_urlsafe(24))
    assert not str(failure.value) and token not in caplog.text
    assert sessions.return_value.__exit__.call_count == 3


async def test_no_http_authentication_surface(app, client, console):
    assert set(app.openapi()["paths"]) == {"/api/v1/health", "/api/v1/health/ready"}
    marker = secrets.token_urlsafe(24)
    response = await client.post("/api/v1/login", headers={"Authorization": "Bearer " + marker})
    assert response.status_code == 404
    assert marker not in response.text and marker not in console.getvalue()
