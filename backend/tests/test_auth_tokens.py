import secrets
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import jwt
import pytest
from pydantic import SecretBytes

from app.auth import AuthenticationFailed, AuthenticationUnavailable, tokens
from app.auth.tokens import AccessTokens, MAX_TOKEN_BYTES

NOW = datetime(2026, 1, 2, 3, 4, 5, 123456, UTC)
SECOND = int(NOW.timestamp())


@pytest.fixture
def codec(monkeypatch):
    class Frozen(datetime):
        @classmethod
        def now(cls, tz=None):
            return NOW.astimezone(tz)

    monkeypatch.setattr(jwt.api_jwt, "datetime", Frozen)
    monkeypatch.setattr(tokens, "datetime", Frozen)
    return AccessTokens(SecretBytes(secrets.token_bytes(32)), "HS256", "test-issuer", "test-api", 300)


@pytest.fixture
def claims(codec):
    return {
        "sub": str(uuid4()), "jti": str(uuid4()), "ver": 1,
        "iss": codec.issuer, "aud": codec.audience,
        "iat": SECOND, "iat_us": 123456, "nbf": SECOND, "exp": SECOND + 300,
    }


def signed(codec, claims, typ="at+jwt", **headers):
    return jwt.encode(claims, codec.key.get_secret_value(), algorithm="HS256",
                      headers={"typ": typ, **headers})


def test_round_trip_and_payload_allowlist(codec, caplog):
    uid = uuid4()
    token = codec.issue(uid, 7)
    subject = codec.validate(token)
    assert (subject.user_id, subject.token_version, subject.issued_at) == (uid, 7, NOW)
    assert len(token) <= MAX_TOKEN_BYTES and token != codec.issue(uid, 7)
    raw = jwt.decode(token, codec.key.get_secret_value(), algorithms=["HS256"],
                     audience=codec.audience, issuer=codec.issuer)
    assert set(raw) == {"iss", "aud", "sub", "jti", "iat", "iat_us", "nbf", "exp", "ver"}
    assert raw["exp"] - raw["iat"] == 300 and UUID(raw["jti"]).version == 4
    assert token not in caplog.text and repr(codec.key.get_secret_value()) not in repr(codec)


@pytest.mark.parametrize("field", ["iss", "aud", "sub", "jti", "iat", "iat_us", "nbf", "exp", "ver"])
def test_missing_claim(codec, claims, field):
    del claims[field]
    with pytest.raises(AuthenticationFailed):
        codec.validate(signed(codec, claims))


@pytest.mark.parametrize("change", [
    {"iss": "wrong"}, {"aud": "wrong"}, {"aud": ["test-api"]}, {"iat": str(SECOND)},
    {"iat": SECOND + 1, "nbf": SECOND + 1}, {"nbf": SECOND + 1},
    {"iat_us": 123457}, {"iat_us": -1}, {"iat_us": 1_000_000}, {"iat_us": False},
    {"exp": SECOND}, {"exp": SECOND - 1}, {"exp": SECOND + 301}, {"exp": SECOND + 1.5},
    {"nbf": SECOND - 1}, {"sub": "invalid"}, {"sub": str(UUID(int=0))}, {"sub": 7},
    {"jti": None}, {"jti": "invalid"}, {"ver": True}, {"ver": 0}, {"ver": 2**64},
    {"role": "ADMIN"}, {"iat": None}, {"iat": []},
])
def test_unacceptable_claims(codec, claims, change):
    with pytest.raises(AuthenticationFailed):
        codec.validate(signed(codec, claims | change))


def test_skew_is_explicit_and_bounded(codec, claims):
    token = signed(codec, claims | {"iat": SECOND - 60, "nbf": SECOND - 60, "exp": SECOND})
    with pytest.raises(AuthenticationFailed):
        codec.validate(token)
    replace(codec, skew=1).validate(token)
    older = signed(codec, claims | {"iat": SECOND - 60, "nbf": SECOND - 60, "exp": SECOND - 1})
    with pytest.raises(AuthenticationFailed):
        replace(codec, skew=1).validate(older)


@pytest.mark.parametrize("kind", ["signature", "unsigned", "algorithm", "wrong-type", "no-type",
                                  "key-selector", "altered", "padded", "duplicate"])
def test_wrong_signature_or_profile(codec, claims, kind, caplog):
    if kind == "signature":
        token = signed(replace(codec, key=SecretBytes(secrets.token_bytes(32))), claims)
    elif kind == "unsigned":
        token = jwt.encode(claims, None, algorithm="none", headers={"typ": "at+jwt"})
    elif kind == "algorithm":
        token = jwt.encode(claims, secrets.token_bytes(64), algorithm="HS512", headers={"typ": "at+jwt"})
    elif kind == "wrong-type":
        token = signed(codec, claims, typ="JWT")
    elif kind == "no-type":
        token = signed(codec, claims, typ=None)
    elif kind == "key-selector":
        token = signed(codec, claims, kid="unrecognized")
    elif kind == "duplicate":
        import json
        payload = json.dumps(claims)[:-1] + ', "ver": 1}'
        token = jwt.api_jws.encode(payload.encode(), codec.key.get_secret_value(),
                                   algorithm="HS256", headers={"typ": "at+jwt"})
    else:
        token = signed(codec, claims)
        if kind == "padded":
            token += "="
        else:
            header, body, signature = token.split(".")
            other_body = signed(codec, claims | {"ver": 2}).split(".")[1]
            token = ".".join([header, other_body, signature])
    with pytest.raises(AuthenticationFailed) as rejected:
        codec.validate(token)
    assert not str(rejected.value) and token not in caplog.text


@pytest.mark.parametrize("raw", [None, b"invalid", "", "a.b", "!.!.!", "\u2603.a.b", "a" * 4097])
def test_invalid_compact_input(codec, raw):
    with pytest.raises(AuthenticationFailed):
        codec.validate(raw)


@pytest.mark.parametrize("changes", [
    {"key": None}, {"key": SecretBytes(b"")}, {"key": SecretBytes(b"a" * 32)},
    {"key": SecretBytes(secrets.token_bytes(31))}, {"key": SecretBytes(bytes(range(32, 64)))},
    {"algorithm": "none"}, {"issuer": " "}, {"audience": ""}, {"lifetime": 0},
    {"lifetime": 901}, {"lifetime": True}, {"skew": -1}, {"skew": 31}, {"skew": 0.1},
])
def test_configuration_fails_closed(codec, changes):
    with pytest.raises(ValueError):
        replace(codec, **changes)


def test_no_default_key_and_invalid_subject(codec):
    with pytest.raises(TypeError):
        AccessTokens()
    for uid, version in [(UUID(int=0), 1), (uuid4(), True), (uuid4(), 0)]:
        with pytest.raises(AuthenticationFailed):
            codec.issue(uid, version)


def test_library_errors_do_not_expose_key(codec, monkeypatch, caplog):
    def fail(*args, **kwargs):
        raise jwt.PyJWTError(repr(codec.key.get_secret_value()))

    monkeypatch.setattr(jwt, "encode", fail)
    with pytest.raises(AuthenticationUnavailable) as error:
        codec.issue(uuid4(), 1)
    assert not str(error.value)
    assert repr(codec.key.get_secret_value()) not in caplog.text
