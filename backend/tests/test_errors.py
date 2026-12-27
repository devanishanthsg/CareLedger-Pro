import pytest
from fastapi import HTTPException
from pydantic import BaseModel

from app.core.errors import AppError, ErrorCode

pytestmark = pytest.mark.anyio
MARKER = "synthetic-private-marker"


class SyntheticBody(BaseModel):
    amount: int


async def test_unknown_route(client):
    response = await client.get("/unregistered")
    assert response.status_code == 404
    assert response.json() == {"error": {
        "code": "RESOURCE_NOT_FOUND",
        "message": "The requested resource was not found.",
        "request_id": response.headers["X-Request-ID"],
    }}


async def test_method_not_allowed(client):
    response = await client.post("/api/v1/health")
    assert response.status_code == 405
    assert "GET" in response.headers["allow"]
    assert response.json()["error"]["code"] == "HTTP_ERROR"


async def test_validation_hides_rejected_values(app, client, console):
    @app.post("/synthetic")
    async def validate(payload: SyntheticBody):
        return payload

    result = await client.post("/synthetic", json={"amount": MARKER})
    assert result.status_code == 422
    assert result.json()["error"]["code"] == "VALIDATION_ERROR"
    assert set(result.json()["error"]) == {"code", "message", "request_id"}
    assert MARKER not in result.text + console.getvalue()


@pytest.mark.parametrize("code,status", [
    (ErrorCode.INVALID_OPERATION, 400),
    (ErrorCode.PAYLOAD_TOO_LARGE, 413),
    (ErrorCode.DEPENDENCY_UNAVAILABLE, 503),
])
async def test_typed_errors(app, client, code, status):
    @app.get("/synthetic")
    async def fail():
        raise AppError(code)

    result = await client.get("/synthetic")
    assert result.status_code == status
    assert result.json()["error"]["code"] == code.name


async def test_framework_headers_and_details(app, client):
    @app.get("/synthetic")
    async def unavailable():
        raise HTTPException(
            503, detail=MARKER, headers={"Retry-After": "10", "X-Internal": MARKER}
        )

    result = await client.get("/synthetic")
    assert result.status_code == 503
    assert result.headers["retry-after"] == "10"
    assert "x-internal" not in result.headers
    assert result.json()["error"]["code"] == "DEPENDENCY_UNAVAILABLE"
    assert MARKER not in result.text


async def test_unexpected_error_safe_with_cors(app, client, console, caplog):
    @app.get("/synthetic")
    async def fail():
        raise RuntimeError(MARKER)

    origin = "http://127.0.0.1:5173"
    result = await client.get("/synthetic", headers={"Origin": origin})
    assert result.status_code == 500
    assert result.headers["access-control-allow-origin"] == origin
    assert result.json() == {"error": {
        "code": "INTERNAL_ERROR",
        "message": "An internal error occurred.",
        "request_id": result.headers["X-Request-ID"],
    }}
    logs = console.getvalue() + caplog.text
    assert "status=500" in logs
    assert MARKER not in logs + result.text
    assert "Traceback" not in logs + result.text
