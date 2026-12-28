import asyncio
import secrets
from threading import Event

import pytest
from argon2 import PasswordHasher, Type, extract_parameters

from app.auth import AuthenticationFailed, AuthenticationUnavailable
from app.auth.passwords import Passwords

pytestmark = pytest.mark.anyio


@pytest.mark.parametrize("length", [15, 128])
async def test_hash_and_verify(length, caplog):
    policy = Passwords(19_456, 2)
    value = secrets.token_hex(64)[:length]
    encoded = await policy.hash(value)
    params = extract_parameters(encoded)
    assert params.type == Type.ID
    assert (params.memory_cost, params.time_cost, params.parallelism) == (19_456, 2, 1)
    assert params.salt_len == 16 and params.hash_len == 32
    assert len(encoded) <= 255 and value not in encoded
    assert await policy.verify(value, encoded)
    assert not await policy.verify("!" + value[1:], encoded)
    assert not policy.needs_upgrade(encoded)
    assert Passwords().needs_upgrade(encoded)
    assert value not in caplog.text and encoded not in caplog.text


async def test_random_salts_and_no_downgrade():
    policy = Passwords()
    value = secrets.token_urlsafe(24)
    first = await policy.hash(value)
    second = await policy.hash(value)
    assert first.split("$")[4] != second.split("$")[4]
    params = extract_parameters(first)
    assert (params.memory_cost, params.time_cost, params.parallelism) == (65_536, 3, 1)
    assert not Passwords(19_456, 2).needs_upgrade(first)


async def test_unicode_normalization_preserves_whitespace():
    policy = Passwords(19_456, 2)
    value = secrets.token_hex(10)
    encoded = await policy.hash(" " + value + "e\u0301")
    assert await policy.verify(" " + value + "\u00e9", encoded)
    assert not await policy.verify(value + "\u00e9", encoded)


@pytest.mark.parametrize("value", [None, b"", "", "x" * 14, "x" * 129, "x" * 257, "\ud800" * 20])
async def test_bad_password_rejected_before_hash(value):
    with pytest.raises(AuthenticationFailed):
        await Passwords().hash(value)


@pytest.mark.parametrize("memory,iterations", [
    (19_455, 2), (65_537, 3), (19_456, 1), (19_456, 5), (19_456.0, 2), (19_456, True),
])
async def test_cost_bounds(memory, iterations):
    with pytest.raises(ValueError):
        Passwords(memory, iterations)


@pytest.mark.parametrize("change", ["variant", "memory", "time", "parallelism", "duplicate",
                                    "version", "short", "long", "empty", "nonstring"])
async def test_malformed_verifier_never_reaches_native_verify(change, monkeypatch, caplog):
    policy = Passwords(19_456, 2)
    value = secrets.token_urlsafe(24)
    encoded = await policy.hash(value)
    bad = {
        "variant": encoded.replace("argon2id", "argon2i"),
        "memory": encoded.replace("19456", "65537"),
        "time": encoded.replace("t=2", "t=5"),
        "parallelism": encoded.replace("p=1", "p=2"),
        "duplicate": encoded.replace("p=1", "p=1,p=1"),
        "version": encoded.replace("v=19", "v=16"),
        "short": encoded[:-1], "long": encoded * 4, "empty": "", "nonstring": None,
    }[change]
    monkeypatch.setattr(PasswordHasher, "verify", lambda *_: pytest.fail("unexpected native call"))
    with pytest.raises(AuthenticationFailed) as rejected:
        await policy.verify(value, bad)
    assert not str(rejected.value) and encoded not in caplog.text and value not in caplog.text


async def test_cancelled_caller_does_not_release_native_slot(monkeypatch):
    started, release, ended = Event(), Event(), Event()

    def blocked(*_):
        started.set()
        release.wait(timeout=3)
        ended.set()
        return ""

    monkeypatch.setattr(PasswordHasher, "hash", blocked)
    value = secrets.token_urlsafe(24)
    task = asyncio.create_task(Passwords().hash(value))
    try:
        assert await asyncio.to_thread(started.wait, 1)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        with pytest.raises(AuthenticationUnavailable):
            await Passwords().hash(value)
        assert not ended.is_set()
    finally:
        release.set()
        assert await asyncio.to_thread(ended.wait, 1)
    # Let the executor's completion callback return the shared slot.
    for _ in range(100):
        await asyncio.sleep(0.005)
        try:
            await Passwords().hash(value)
            return
        except AuthenticationUnavailable:
            continue
    pytest.fail("native slot leaked")
