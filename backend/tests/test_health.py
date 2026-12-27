import httpx
import pytest

from app.api.v1.health import core_ready, decide_readiness

pytestmark = pytest.mark.anyio
HEALTH = "/api/v1/health"


async def test_liveness(client):
    result = await client.get(HEALTH)
    assert result.status_code == 200
    assert result.json() == {"status": "UP"}


async def test_readiness_reports_only_current_capabilities(app, client):
    # Keep N01's healthy-core assertion independent of MySQL availability.
    app.dependency_overrides[core_ready] = lambda: True
    result = await client.get(HEALTH + "/ready")
    assert result.status_code == 200
    assert result.json() == {
        "status": "DEGRADED",
        "core_api": "READY",
        "training": "TEMPORARILY_UNAVAILABLE",
    }


async def test_injected_core_failure_is_isolated(app, client, make_app):
    app.dependency_overrides[core_ready] = lambda: False
    result = await client.get(HEALTH + "/ready")
    assert result.status_code == 503
    assert result.json() == {
        "status": "NOT_READY",
        "core_api": "NOT_READY",
        "training": "TEMPORARILY_UNAVAILABLE",
    }
    assert (await client.get(HEALTH)).json() == {"status": "UP"}
    other = make_app(app_name="Separate instance")
    assert other.title != app.title
    assert core_ready not in other.dependency_overrides
    assert decide_readiness(True, True).status == "READY"


async def test_startup_and_shutdown(make_app):
    app = make_app()
    events = iter([{"type": "lifespan.startup"}, {"type": "lifespan.shutdown"}])
    messages = []

    async def receive():
        return next(events)

    async def send(message):
        messages.append(message["type"])

    await app({"type": "lifespan", "asgi": {"version": "3.0"}, "state": {}}, receive, send)
    assert messages == ["lifespan.startup.complete", "lifespan.shutdown.complete"]


async def test_no_future_or_unversioned_routes(client):
    for path in ("/health", "/api/v2/health", HEALTH + "/details", HEALTH + "/resources",
                 "/api/v1/auth/login", "/api/v1/training/sessions"):
        assert (await client.get(path)).status_code == 404


async def test_development_openapi(client):
    for path in ("/docs", "/redoc"):
        response = await client.get(path)
        assert response.status_code == 200 and "/openapi.json" in response.text
    result = await client.get("/openapi.json")
    assert result.status_code == 200
    schema = result.json()
    assert schema["info"] == {"title": "CareLedger-Pro", "version": "1.0.0"}
    assert set(schema["paths"]) == {HEALTH, HEALTH + "/ready"}
    for path, success in [(HEALTH, "Liveness"), (HEALTH + "/ready", "Readiness")]:
        assert set(schema["paths"][path]) == {"get"}
        responses = schema["paths"][path]["get"]["responses"]
        expected = {"200": success, "500": "ErrorResponse", "405": "ErrorResponse"}
        if success == "Readiness":
            expected["503"] = "Readiness"
        for status, model in expected.items():
            ref = responses[status]["content"]["application/json"]["schema"]["$ref"]
            assert ref == f"#/components/schemas/{model}"
            assert model in schema["components"]["schemas"]


async def test_disabled_documentation(make_app):
    app = make_app(app_env="production")
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://testserver"
    ) as session:
        for path in ("/docs", "/redoc", "/openapi.json"):
            result = await session.get(path)
            assert result.status_code == 404
            assert result.json()["error"]["request_id"] == result.headers["X-Request-ID"]
