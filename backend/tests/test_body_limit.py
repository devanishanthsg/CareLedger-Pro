"""Exercise raw ASGI frames through an isolated copy of the application stack."""

import asyncio
import json
from io import StringIO
from uuid import UUID

import pytest
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, ConfigDict
from starlette.datastructures import Headers
from starlette.exceptions import HTTPException

from app.core.errors import request_id
from app.middleware import body_limit

pytestmark = pytest.mark.anyio
LIMIT = 32_768
MARKER = "private-synthetic-value"
JSON = (b"content-type", b"application/json")
LENGTH = b"content-length"
CHUNKED = (b"transfer-encoding", b"chunked")
ORIGIN = "http://127.0.0.1:5173"
VALID = b'{"text":"private-synthetic-value"}'


class Sample(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    text: str


@pytest.fixture
def harness(monkeypatch, make_app):
    from app import main

    routes = APIRouter(route_class=body_limit.BoundedJSONRoute)
    calls = []

    @routes.post("/sample")
    async def sample(request: Request, payload: Sample):
        calls.append(await request.body())
        if payload.text == "fail":
            raise RuntimeError(MARKER)
        return {"length": len(payload.text)}

    @routes.post("/optional")
    async def optional(request: Request, payload: Sample | None = None):
        calls.append(await request.body())
        return {"empty": payload is None}

    isolated = APIRouter()
    isolated.include_router(main.router)
    isolated.include_router(routes)
    monkeypatch.setattr(main, "router", isolated)
    app = make_app()
    stream = StringIO()
    app.state.request_logger.handlers[0].setStream(stream)
    return app, calls, stream


async def exchange(harness, chunks, status, headers=(JSON,), *, path="sample", method="POST",
                   reads=None, receiver=None, invoked=False):
    app, calls, stream = harness
    scope = {
        "type": "http", "method": method, "path": "/api/v1/" + path,
        "query_string": MARKER.encode(), "scheme": "http", "http_version": "1.1",
        "headers": [*headers, (b"x-request-id", MARKER.encode())],
    }
    sent = []
    count = 0

    async def receive():
        nonlocal count
        count += 1
        if receiver:
            return await receiver()
        assert count <= len(chunks), "unexpected drain or replay"
        part = chunks[count - 1]
        if part is None:
            return {"type": "http.disconnect"}
        return {"type": "http.request", "body": part, "more_body": count < len(chunks)}

    async def send(message):
        sent.append(message)

    try:
        await app(scope, receive, send)
    finally:
        assert request_id.get(None) is None
        assert MARKER not in stream.getvalue() + repr(sent)
        if not invoked:
            assert not calls
    if not receiver:
        assert count == (len(chunks) if reads is None else reads)
    if status is None:
        assert not sent
        return
    start, end = sent
    assert start["type"] == "http.response.start" and start["status"] == status
    assert end["type"] == "http.response.body" and not end.get("more_body")
    response = Headers(raw=start["headers"])
    identifier, = response.getlist("x-request-id")
    assert UUID(identifier).version == 4 and identifier in stream.getvalue()
    if invoked:
        assert calls == [b"".join(chunks)]
    if status >= 400:
        code = {400: "INVALID_OPERATION", 404: "RESOURCE_NOT_FOUND",
                413: "PAYLOAD_TOO_LARGE", 422: "VALIDATION_ERROR",
                500: "INTERNAL_ERROR"}.get(status, "HTTP_ERROR")
        payload = json.loads(end["body"])
        assert set(payload) == {"error"}
        error = payload["error"]
        assert set(error) == {"code", "message", "request_id"}
        assert error["code"] == code and error["request_id"] == identifier
        assert error["message"] and "Traceback" not in error["message"]
    return response


@pytest.mark.parametrize("size", [LIMIT - 1, LIMIT, LIMIT + 1])
@pytest.mark.parametrize("declared", [True, False])
async def test_json_boundary(harness, size, declared):
    headers = [JSON]
    if declared:
        headers.append((LENGTH, str(size).encode()))
    await exchange(harness, [VALID.ljust(size)], 413 if size > LIMIT else 200, headers,
                   reads=0 if declared and size > LIMIT else 1, invoked=size <= LIMIT)


async def test_empty_optional_body(harness):
    await exchange(harness, [b""], 200, [(LENGTH, b"0")], path="optional", invoked=True)


async def test_chunked_exact_with_empty_frame(harness):
    chunks = [VALID, b"", b" " * (LIMIT - len(VALID))]
    await exchange(harness, chunks, 200, [JSON, CHUNKED], invoked=True)


async def test_utf8_split_at_limit(harness):
    raw = json.dumps({"text": '["\\' + "\u20ac" + "]" * 1500}, ensure_ascii=False).encode()
    split = raw.index(b"\xe2") + 1
    await exchange(harness, [raw[:split], raw[split:].ljust(LIMIT - split)], 200,
                   [(b"content-type", b'application/json; charset="utf-8"')], invoked=True)


@pytest.mark.parametrize("framing", [CHUNKED, (LENGTH, b"1")])
async def test_overflow_stops_before_draining(harness, framing):
    await exchange(harness, [VALID.ljust(LIMIT), b"x", b"unread"], 413, [JSON, framing], reads=2)


@pytest.mark.parametrize("bad,status", [
    ([(LENGTH, b"32769")], 413),
    ([(LENGTH, b"9" * 5000)], 413),
    ([(LENGTH, b"-1")], 400),
    ([(LENGTH, b"+1")], 400),
    ([(LENGTH, b"1.5")], 400),
    ([(LENGTH, b"")], 400),
    ([(LENGTH, b"1"), (b"Content-Length", b"2")], 400),
    ([(LENGTH, b"1"), (LENGTH, b"1")], 400),
    ([(LENGTH, b"1"), CHUNKED], 400),
    ([(b"transfer-encoding", b"gzip, chunked")], 400),
    ([(b"content-encoding", b"gzip")], 415),
    ([JSON], 415),
])
async def test_invalid_headers_never_read_body(harness, bad, status):
    await exchange(harness, [], status, [JSON, *bad])


@pytest.mark.parametrize("declared", [b"1", b"32768"])
async def test_mismatched_length_after_final_event(harness, declared):
    await exchange(harness, [VALID, b""], 400, [JSON, (LENGTH, declared)])


@pytest.mark.parametrize("media", [
    b"text/plain", b"multipart/form-data", b"application/json;charset=utf-16",
])
async def test_unsupported_media(harness, media):
    await exchange(harness, [], 415, [(b"content-type", media)])


async def test_missing_media_with_content(harness):
    await exchange(harness, [VALID], 415, [])


@pytest.mark.parametrize("raw", [
    b"", b'{"text":"\xff"}', b'{"text":', b"{}", b'{"text":"ok","extra":1}', b'{"text":1}',
    b'{"text":"first","te\\u0078t":"last"}', b'{"text":NaN}', b'{"text":1e9999}',
    b'{"text":' + b"1" * 5000 + b"}", b"[" * 1000 + b"]" * 1000,
    b"[" + b"0," * 1024 + b"0]",
], ids=["empty", "utf8", "malformed", "missing", "extra", "type", "duplicate",
        "nan", "overflow", "long-number", "depth", "breadth"])
async def test_invalid_json_or_schema(harness, raw, monkeypatch):
    if raw not in (b"", b"{}", b'{"text":"ok","extra":1}', b'{"text":1}'):
        async def unexpected_decode(*args):
            pytest.fail("invalid content reached framework decoding")

        monkeypatch.setattr(Request, "json", unexpected_decode)
    await exchange(harness, [raw], 422)


@pytest.mark.parametrize("origin", [ORIGIN, "https://denied.test"])
async def test_cors_on_early_rejection(harness, origin):
    headers = await exchange(harness, [], 413, [JSON, (LENGTH, b"32769"), (b"origin", origin.encode())])
    assert headers.get("access-control-allow-origin") == (ORIGIN if origin == ORIGIN else None)


async def test_handler_failure_is_sanitized(harness):
    await exchange(harness, [b'{"text":"fail"}'], 500, invoked=True)


async def test_disconnect_before_final_frame(harness):
    await exchange(harness, [VALID, None], None)


async def test_cancellation_propagates(harness):
    async def cancelled():
        raise asyncio.CancelledError

    with pytest.raises(asyncio.CancelledError):
        await exchange(harness, [], None, receiver=cancelled)


@pytest.mark.parametrize("idle", [True, False])
async def test_receive_deadlines(harness, monkeypatch, idle):
    async def receive():
        if idle:
            await asyncio.Event().wait()
        return {"type": "http.request", "more_body": True}

    monkeypatch.setattr(body_limit, "IDLE_SECONDS" if idle else "RECEIVE_SECONDS", 0.01)
    await asyncio.wait_for(exchange(harness, [], 408, receiver=receive), timeout=2)


@pytest.mark.parametrize("size", [LIMIT, LIMIT + 1])
async def test_transport_only_multipart(size):
    # Opaque content including framing. No file, parser or upload route.
    prefix, suffix = b"--test\r\n", b"\r\n--test--\r\n"
    parts = iter([prefix, b"x" * (size - len(prefix) - len(suffix)), suffix])
    headers = Headers({"content-type": "multipart/form-data; boundary=test"})

    async def receive():
        part = next(parts)
        return {"type": "http.request", "body": part, "more_body": part != suffix}

    if size > LIMIT:
        with pytest.raises(HTTPException) as exc:
            await body_limit.read_bounded_body(receive, headers)
        assert exc.value.status_code == 413
    else:
        raw = await body_limit.read_bounded_body(receive, headers)
        assert len(raw) == size and raw.startswith(prefix) and raw.endswith(suffix)


@pytest.mark.parametrize("method,path,status", [
    ("GET", "health", 200), ("GET", "unregistered", 404), ("GET", "sample", 405),
    ("POST", "health", 405),
])
async def test_no_body_read_on_unrelated_routes(harness, method, path, status):
    await exchange(harness, [], status, [(LENGTH, b"32769")], method=method, path=path)


async def test_preflight_and_lifespan_bypass(harness):
    app, _, _ = harness
    async with app.router.lifespan_context(app):
        await exchange(harness, [], 400, [(b"origin", ORIGIN.encode()),
                       (b"access-control-request-method", b"POST")], method="OPTIONS")


@pytest.mark.parametrize("method", ["GET", "POST"])
async def test_factory_rejects_unprotected_body_routes(make_app, monkeypatch, method):
    from app import main

    routes = APIRouter()

    @routes.api_route("/unguarded", methods=[method], include_in_schema=False)
    async def unsafe(payload: Sample):
        return {}

    monkeypatch.setattr(main, "router", routes)
    with pytest.raises(RuntimeError, match="bounded admission"):
        make_app()


@pytest.mark.parametrize("raw", [True, False])
async def test_factory_checks_raw_writes_and_inherited_fields(make_app, monkeypatch, raw):
    from app import main

    async def consume(payload: Sample):
        return payload

    async def handler(request: Request):
        return {}

    routes = APIRouter()
    if raw:
        routes.post("/unsafe")(handler)
    else:
        routes.get("/unsafe", dependencies=[Depends(consume)])(handler)
    monkeypatch.setattr(main, "router", routes)
    with pytest.raises(RuntimeError, match="bounded admission"):
        make_app()


async def test_no_synthetic_routes_or_models(app):
    schema = app.openapi()
    assert set(schema["paths"]) == {"/api/v1/health", "/api/v1/health/ready"}
    assert "Sample" not in schema["components"]["schemas"]


async def test_oversized_chunk_is_never_copied(harness, monkeypatch):
    copied = []

    class TrackedBuffer(bytearray):
        def extend(self, part):
            copied.append(len(part))
            super().extend(part)

    monkeypatch.setattr(body_limit, "bytearray", TrackedBuffer, raising=False)
    await exchange(harness, [b"{", b"x" * LIMIT, b"unread"], 413, reads=2)
    assert copied == [1]


async def test_missing_required_media_never_guesses_json(harness):
    await exchange(harness, [], 415, [(b"content-type", b"")])
