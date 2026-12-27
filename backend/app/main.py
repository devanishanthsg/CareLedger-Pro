from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.routing import iter_route_contexts
from starlette.concurrency import run_in_threadpool

from app.api.v1.router import router
from app.core.config import Settings
from app.db.engine import Database
from app.core.errors import UnexpectedErrorBoundary, register_handlers
from app.core.logging import request_logger
from app.middleware.body_limit import BoundedJSONRoute
from app.middleware.request_context import REQUEST_HEADER, ApiCORS, RequestContext


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings()
    logger = request_logger("DEBUG" if config.debug else config.log_level)

    @asynccontextmanager
    async def lifespan(instance: FastAPI):
        database = Database(config) if config.db_password else None
        instance.state.database = database
        try:
            yield
        finally:
            instance.state.database = None
            if database is not None:
                await run_in_threadpool(database.dispose)

    application = FastAPI(
        lifespan=lifespan,
        title=config.app_name,
        version="1.0.0",
        debug=False,  # No HTTP tracebacks, even during local diagnostics.
        openapi_url="/openapi.json" if config.show_docs else None,
        docs_url="/docs" if config.show_docs else None,
        redoc_url="/redoc" if config.show_docs else None,
        swagger_ui_oauth2_redirect_url=None,
        redirect_slashes=False,
    )
    application.state.settings = config
    application.state.request_logger = logger
    register_handlers(application)
    application.include_router(router, prefix=config.api_prefix)

    # Last added runs first. Correlate preflights as well as application errors.
    application.add_middleware(UnexpectedErrorBoundary)
    application.add_middleware(
        ApiCORS,
        allow_origins=config.allowed_origins,
        allow_methods=["GET"],
        allow_headers=["Authorization", "Content-Type", "Idempotency-Key"],
        expose_headers=[REQUEST_HEADER],
        allow_credentials=False,
    )
    # Included routers can report a relative path. Starlette's documentation
    # routes supply only an endpoint, so index their declared paths as well.
    templates = {}
    for route in iter_route_contexts(application.routes):
        # Check effective routes, including body fields inherited from dependencies.
        has_body = getattr(route, "body_field", None) is not None
        body_methods = (route.methods or set()) - {"GET", "HEAD", "OPTIONS"}
        if (has_body or body_methods) and not isinstance(route.original_route, BoundedJSONRoute):
            raise RuntimeError("Body-consuming API routes require bounded admission")
        if route.path:
            templates[id(route.original_route)] = route.path
            templates[id(route.endpoint)] = route.path
    application.add_middleware(RequestContext, logger=logger, templates=templates)
    logger.debug("Health and readiness routes registered")
    return application


app = create_app()


if __name__ == "__main__":
    import uvicorn

    settings = app.state.settings
    uvicorn.run(
        app, host=settings.backend_host, port=settings.backend_port,
        access_log=False, proxy_headers=False, log_level="warning",
    )
