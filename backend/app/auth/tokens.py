"""Private access-token profile for one issuer and verifier trust boundary."""

import json
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import jwt
from jwt.utils import base64url_decode, base64url_encode
from pydantic import SecretBytes

from app.auth import AuthenticationFailed, AuthenticationUnavailable

MAX_TOKEN_BYTES = 4096
_TYPE = "at+jwt"
_CLAIMS = {"sub", "jti", "iss", "aud", "iat", "iat_us", "nbf", "exp", "ver"}
_LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}")


@dataclass(frozen=True, slots=True)
class Subject:
    user_id: UUID
    token_version: int
    issued_at: datetime


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError
    return result


def _check_format(token: str, algorithm: str) -> None:
    """Reject ambiguous encodings. No unverified value selects a key or algorithm."""
    if not isinstance(token, str) or not 0 < len(token) <= MAX_TOKEN_BYTES:
        raise ValueError
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError
    for index, part in enumerate(parts):
        raw = base64url_decode(part.encode("ascii"))
        if not part or base64url_encode(raw).decode("ascii") != part:
            raise ValueError
        if index < 2:
            obj = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
            if not isinstance(obj, dict):
                raise ValueError
            if index == 0 and obj != {"alg": algorithm, "typ": _TYPE}:
                raise ValueError
            if index == 1 and set(obj) != _CLAIMS:
                raise ValueError


def _uuid(value: str) -> UUID:
    if not isinstance(value, str):
        raise ValueError
    identifier = UUID(value)
    if identifier.version != 4 or str(identifier) != value:
        raise ValueError
    return identifier


def _valid_version(value: int) -> bool:
    return type(value) is int and 1 <= value < 2**64


@dataclass(frozen=True, slots=True)
class AccessTokens:
    key: SecretBytes = field(repr=False)
    algorithm: str
    issuer: str
    audience: str
    lifetime: int
    skew: int = 0

    def __post_init__(self):
        # Require raw random material, not a password, PEM, or template string.
        key = self.key.get_secret_value() if isinstance(self.key, SecretBytes) else None
        if (not isinstance(key, bytes) or len(key) != 32 or len(set(key)) < 16
                or all(32 <= b <= 126 for b in key) or self.algorithm != "HS256"
                or type(self.lifetime) is not int or not 1 <= self.lifetime <= 900
                or type(self.skew) is not int or not 0 <= self.skew <= 30
                or not all(isinstance(s, str) and _LABEL.fullmatch(s)
                           for s in (self.issuer, self.audience))):
            raise ValueError("Invalid access token configuration")

    def issue(self, user_id: UUID, token_version: int) -> str:
        if not isinstance(user_id, UUID) or user_id.version != 4 or not _valid_version(token_version):
            raise AuthenticationFailed
        now = datetime.now(UTC)
        seconds = int(now.timestamp())
        # iat_us is the fractional part of iat, matching MySQL DATETIME(6).
        claims = {
            "iss": self.issuer, "aud": self.audience, "sub": str(user_id),
            "iat": seconds, "iat_us": now.microsecond, "nbf": seconds,
            "exp": seconds + self.lifetime, "jti": str(uuid4()), "ver": token_version,
        }
        try:
            return jwt.encode(claims, self.key.get_secret_value(), algorithm=self.algorithm,
                              headers={"typ": _TYPE})
        except (jwt.PyJWTError, ValueError, TypeError):
            raise AuthenticationUnavailable from None

    def validate(self, token: str) -> Subject:
        try:
            _check_format(token, self.algorithm)
            claims = jwt.decode(
                token, self.key.get_secret_value(), algorithms=[self.algorithm],
                issuer=self.issuer, audience=self.audience, leeway=self.skew,
                options={"require": sorted(_CLAIMS), "strict_aud": True,
                         "enforce_minimum_key_length": True},
            )
            if any(type(claims[k]) is not int for k in ("iat", "iat_us", "nbf", "exp")):
                raise ValueError
            iat = claims["iat"]
            if (iat < 0 or claims["nbf"] != iat or not 0 <= claims["iat_us"] < 1_000_000
                    or not 0 < claims["exp"] - iat <= self.lifetime
                    or not _valid_version(claims["ver"])):
                raise ValueError
            issued = datetime.fromtimestamp(iat, UTC).replace(microsecond=claims["iat_us"])
            if issued > datetime.now(UTC) + timedelta(seconds=self.skew):
                raise ValueError
            _uuid(claims["jti"])
            return Subject(_uuid(claims["sub"]), claims["ver"], issued)
        except (jwt.PyJWTError, ValueError, TypeError, OverflowError, RecursionError, OSError):
            raise AuthenticationFailed from None
