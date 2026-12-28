"""One process-wide Argon2 job at a time, with no application wait queue."""

import asyncio
import re
import unicodedata
from dataclasses import dataclass
from threading import BoundedSemaphore

from argon2 import PasswordHasher, Type, extract_parameters
from argon2.exceptions import Argon2Error, VerificationError

from app.auth import AuthenticationFailed, AuthenticationUnavailable

_SLOT = BoundedSemaphore(1)
# Only our version, fixed salt and tag sizes, and canonical positive costs.
_ENCODING = re.compile(
    r"\$argon2id\$v=19\$m=[1-9][0-9]{4},t=[2-4],p=1"
    r"\$[A-Za-z0-9+/]{21}[AQgw]\$[A-Za-z0-9+/]{42}[AEIMQUYcgkosw048]"
)


async def _run(operation, *args):
    loop = asyncio.get_running_loop()
    if not _SLOT.acquire(blocking=False):
        raise AuthenticationUnavailable
    try:
        job = loop.run_in_executor(None, operation, *args)
    except RuntimeError:
        _SLOT.release()
        raise AuthenticationUnavailable from None

    def finished(result):
        _SLOT.release()
        if not result.cancelled():
            result.exception()  # Retrieve even if the awaiting request was cancelled.

    # A cancelled request cannot release capacity while the native call is running.
    job.add_done_callback(finished)
    return await asyncio.shield(job)


def _normalize(password: str) -> str:
    if not isinstance(password, str) or len(password) > 256:
        raise AuthenticationFailed
    value = unicodedata.normalize("NFC", password)
    if not 15 <= len(value) <= 128 or any(0xD800 <= ord(c) <= 0xDFFF for c in value):
        raise AuthenticationFailed
    return value


def _parameters(encoded: str):
    if not isinstance(encoded, str) or len(encoded) > 255 or not _ENCODING.fullmatch(encoded):
        raise AuthenticationFailed
    try:
        params = extract_parameters(encoded)
    except ValueError:
        raise AuthenticationFailed from None
    if not 19_456 <= params.memory_cost <= 65_536:
        raise AuthenticationFailed
    return params


@dataclass(frozen=True, slots=True)
class Passwords:
    memory_kib: int = 65_536
    iterations: int = 3

    def __post_init__(self):
        if (type(self.memory_kib) is not int or not 19_456 <= self.memory_kib <= 65_536
                or type(self.iterations) is not int or not 2 <= self.iterations <= 4):
            raise ValueError("Invalid Argon2id cost")

    def _hasher(self) -> PasswordHasher:
        return PasswordHasher(memory_cost=self.memory_kib, time_cost=self.iterations,
                              parallelism=1, type=Type.ID, salt_len=16, hash_len=32)

    async def hash(self, password: str) -> str:
        value = _normalize(password)
        try:
            return await _run(self._hasher().hash, value)
        except (Argon2Error, ValueError):
            raise AuthenticationUnavailable from None

    async def verify(self, password: str, encoded: str) -> bool:
        value = _normalize(password)
        _parameters(encoded)
        try:
            return await _run(self._hasher().verify, encoded, value)
        except (VerificationError, ValueError):
            return False

    def needs_upgrade(self, encoded: str) -> bool:
        """Report a stronger target without suggesting any cost downgrade."""
        params = _parameters(encoded)
        return (params.memory_cost <= self.memory_kib and params.time_cost <= self.iterations
                and self._hasher().check_needs_rehash(encoded))

    def matches_policy(self, encoded: str) -> bool:
        _parameters(encoded)
        return not self._hasher().check_needs_rehash(encoded)
