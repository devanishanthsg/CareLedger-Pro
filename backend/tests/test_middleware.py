import asyncio
import re

import pytest

from app.core.errors import request_id

pytestmark = pytest.mark.anyio
HEALTH = "/api/v1/health"
ORIGIN = "http://127.0.0.1:5173"


async def test_correlation_isolated_during_overlapping_requests(app, client):
    arrived = asyncio.Barrier(2)

    @app.get("/synthetic")
    async def overlap():
        first = request_id.get()
        await arrived.wait()
        return {"before": str(first), "after": str(request_id.get())}

    results = await asyncio.wait_for(
        asyncio.gather(client.get("/synthetic"), client.get("/synthetic")), timeout=5
    )
    ids = [result.headers["X-Request-ID"] for result in results]
    assert ids[0] != ids[1]
    for result, identifier in zip(results, ids, strict=True):
        assert result.json() == {"before": identifier, "after": identifier}
    assert request_id.get(None) is None
    await client.get("/missing")
    assert request_id.get(None) is None


async def test_client_identifiers_and_sensitive_data_never_logged(app, client, console):
    marker = "synthetic-redaction-marker"

    @app.get("/synthetic/{item}")
    async def route(item: str):
        return {"ok": True}

    response = await client.get(
        f"/synthetic/{marker}?extra={marker}",
        headers={"X-Request-ID": marker + "\r\nforged-line",
                 "Authorization": "Bearer " + marker, "Cookie": "id=" + marker},
    )
    error = await client.get(f"/unknown/{marker}")
    logs = console.getvalue()
    assert response.status_code == 200
    assert error.status_code == 404
    assert marker not in logs and "forged-line" not in logs
    assert response.headers["X-Request-ID"] != error.headers["X-Request-ID"]
    assert response.headers["X-Request-ID"] in logs
    assert error.headers["X-Request-ID"] in logs
    assert "method=GET route=/synthetic/{item} status=200" in logs
    assert "route=<unmatched> status=404" in logs
    assert re.search(r"T\d{2}:\d{2}:\d{2}\.\d{3}Z INFO .*duration_ms=\d+\.\d+", logs)


async def test_multiple_factories_do_not_duplicate_logs(app, make_app, client, console):
    other = make_app(log_level="WARNING")
    assert len(app.state.request_logger.handlers) == 1
    assert len(other.state.request_logger.handlers) == 1
    assert app.state.request_logger is not other.state.request_logger
    result = await client.get(HEALTH)
    logs = console.getvalue()
    assert logs.count(result.headers["X-Request-ID"]) == 1
    assert "route=/api/v1/health " in logs


async def test_docs_log_declared_path_without_query(client, console):
    result = await client.get("/docs?private=synthetic-value")
    assert result.status_code == 200
    logs = console.getvalue()
    assert "route=/docs status=200" in logs
    assert "synthetic-value" not in logs


async def test_allowed_origin_and_exposed_header(client):
    response = await client.get(HEALTH, headers={"Origin": ORIGIN})
    assert response.headers["access-control-allow-origin"] == ORIGIN
    assert response.headers["access-control-expose-headers"] == "X-Request-ID"
    assert "access-control-allow-credentials" not in response.headers
    untrusted = await client.get(HEALTH, headers={"Origin": "https://other.test"})
    assert "access-control-allow-origin" not in untrusted.headers


async def test_allowed_preflight(client):
    result = await client.options(HEALTH, headers={
        "Origin": ORIGIN,
        "Access-Control-Request-Method": "GET",
        "Access-Control-Request-Headers": "Authorization,Content-Type,Idempotency-Key",
    })
    assert result.status_code == 200
    assert result.headers["access-control-allow-origin"] == ORIGIN
    assert result.headers["access-control-allow-methods"] == "GET"
    allowed = result.headers["access-control-allow-headers"].lower()
    for name in ("authorization", "content-type", "idempotency-key"):
        assert name in allowed


@pytest.mark.parametrize("origin,method,header", [
    ("https://other.test", "GET", "authorization"),
    (ORIGIN, "DELETE", "authorization"),
    (ORIGIN, "GET", "x-unapproved"),
])
async def test_rejected_preflight(client, origin, method, header):
    result = await client.options(HEALTH, headers={
        "Origin": origin,
        "Access-Control-Request-Method": method,
        "Access-Control-Request-Headers": header,
    })
    assert result.status_code == 400
    assert result.json()["error"]["code"] == "INVALID_OPERATION"
    if origin != ORIGIN:
        assert "access-control-allow-origin" not in result.headers
