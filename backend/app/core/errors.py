from contextvars import ContextVar
from enum import Enum
from uuid import UUID

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.schemas.errors import ErrorInfo, ErrorResponse

request_id: ContextVar[UUID] = ContextVar("request_id")


class ErrorCode(Enum):
    # Only reviewed, static messages go on the wire.
    INVALID_OPERATION = 400, "The requested operation is invalid."
    RESOURCE_NOT_FOUND = 404, "The requested resource was not found."
    PAYLOAD_TOO_LARGE = 413, "The request exceeds the permitted size."
    VALIDATION_ERROR = 422, "The request contains invalid fields."
    INTERNAL_ERROR = 500, "An internal error occurred."
    DEPENDENCY_UNAVAILABLE = 503, "A required dependency is temporarily unavailable."


class AppError(Exception):
    def __init__(self, code: ErrorCode) -> None:
        super().__init__(code.name)
        self.code = code


def error_response(code: ErrorCode, headers: dict[str, str] | None = None) -> JSONResponse:
    status, message = code.value
    return _response(status, code.name, message, headers)


def _response(
    status: int, code: str, message: str, headers: dict[str, str] | None
) -> JSONResponse:
    body = ErrorResponse(error=ErrorInfo(code=code, message=message, request_id=request_id.get()))
    return JSONResponse(body.model_dump(mode="json"), status_code=status, headers=headers)


def register_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def application_error(_: Request, exc: AppError) -> JSONResponse:
        return error_response(exc.code)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        # Even framework validation messages and field locations may contain input.
        return error_response(ErrorCode.VALIDATION_ERROR)

    @app.exception_handler(HTTPException)
    async def http_error(_: Request, exc: HTTPException) -> JSONResponse:
        headers = {
            key: value for key, value in (exc.headers or {}).items()
            if key.lower() in {"allow", "retry-after", "www-authenticate"}
            and value.isascii() and value.isprintable()
        }
        for code in ErrorCode:
            if exc.status_code == code.value[0]:
                return error_response(code, headers)
        return _response(exc.status_code, "HTTP_ERROR", "The request could not be completed.", headers)


class UnexpectedErrorBoundary:
    """Handle errors inside CORS before Starlette can re-raise them to server logs."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        started = False

        async def track_start(message: Message) -> None:
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
            await send(message)

        try:
            await self.app(scope, receive, track_start)
        except Exception:
            if started:
                # The status is already on the wire. Abort without exposing the cause.
                raise RuntimeError("Response interrupted after headers") from None
            await error_response(ErrorCode.INTERNAL_ERROR)(scope, receive, send)
