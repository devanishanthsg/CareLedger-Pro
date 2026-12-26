from io import StringIO
from uuid import UUID

import httpx
import pytest

from app.core.config import Settings


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch):
    for field in Settings.model_fields:
        monkeypatch.delenv(field.upper(), raising=False)
        monkeypatch.delenv(field.lower(), raising=False)


@pytest.fixture
def make_app():
    from app.main import create_app

    def factory(**overrides):
        return create_app(Settings(_env_file=None, **overrides))

    return factory


@pytest.fixture
def app(make_app):
    return make_app()


@pytest.fixture
def console(app):
    # Exercise the real formatter without binding to pytest's per-phase stderr.
    stream = StringIO()
    app.state.request_logger.handlers[0].setStream(stream)
    return stream


async def check_request_id(response):
    values = response.headers.get_list("X-Request-ID")
    assert len(values) == 1
    identifier = UUID(values[0])
    assert identifier.version == 4 and str(identifier) == values[0]
    if response.is_error:
        await response.aread()
        if "error" in response.json():
            assert response.json()["error"]["request_id"] == values[0]


@pytest.fixture
async def client(app):
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://testserver",
            event_hooks={"response": [check_request_id]},
        ) as session:
            yield session
