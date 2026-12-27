import logging
from time import perf_counter
from uuid import uuid4

from starlette.datastructures import Headers, MutableHeaders
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import Response
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.errors import ErrorCode, error_response, request_id

REQUEST_HEADER = "X-Request-ID"


class ApiCORS(CORSMiddleware):
    def preflight_response(self, request_headers: Headers) -> Response:
        result = super().preflight_response(request_headers)
        if result.status_code == 400:
            headers = {
                k: v for k, v in result.headers.items()
                if k.startswith("access-control-") or k == "vary"
            }
            return error_response(ErrorCode.INVALID_OPERATION, headers)
        return result


class RequestContext:
    def __init__(self, app: ASGIApp, logger: logging.Logger, templates: dict[int, str]) -> None:
        self.app = app
        self.logger = logger
        self.templates = templates

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        identifier = uuid4()
        token = request_id.set(identifier)
        start = perf_counter()
        status = 500

        async def correlate(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                MutableHeaders(scope=message)[REQUEST_HEADER] = str(identifier)
            await send(message)

        try:
            await self.app(scope, receive, correlate)
        finally:
            request_id.reset(token)
            method = scope["method"]
            if method not in {"GET", "POST", "PATCH", "PUT", "DELETE", "HEAD", "OPTIONS"}:
                method = "OTHER"
            # Only a server-declared template is safe. Never fall back to scope["path"].
            matched = scope.get("route") or scope.get("endpoint")
            route = self.templates.get(id(matched), getattr(matched, "path", "<unmatched>"))
            self.logger.log(
                logging.ERROR if status >= 500 else logging.INFO,
                "request_id=%s method=%s route=%s status=%d duration_ms=%.3f",
                identifier, method, route, status, (perf_counter() - start) * 1000,
            )
