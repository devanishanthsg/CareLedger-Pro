"""Request admission for explicitly selected REST routes, before FastAPI parsing."""

import json
import math
import re

from anyio import fail_after
from anyio.lowlevel import checkpoint
from fastapi.routing import APIRoute
from starlette.datastructures import Headers
from starlette.exceptions import HTTPException
from starlette.types import Message, Receive, Scope, Send

MAX_BODY_BYTES = 32_768
RECEIVE_SECONDS = 10
IDLE_SECONDS = 5
_JSON_MEDIA = re.compile(
    r'application/json(?:[ \t]*;[ \t]*charset[ \t]*=[ \t]*(?:utf-8|"utf-8"))?', re.I | re.ASCII
)


def _declared_length(headers: Headers) -> int | None:
    lengths = headers.getlist("content-length")
    transfers = headers.getlist("transfer-encoding")
    if transfers and (lengths or len(transfers) != 1 or transfers[0].lower() != "chunked"):
        raise HTTPException(400)
    if not lengths:
        return None
    value = lengths[0].strip(" \t")
    if len(lengths) != 1 or not value.isascii() or not value.isdecimal():
        raise HTTPException(400)
    # Never convert an attacker-sized decimal string to an integer.
    digits = value.lstrip("0") or "0"
    if len(digits) > len(str(MAX_BODY_BYTES)) or int(digits) > MAX_BODY_BYTES:
        raise HTTPException(413)
    return int(digits)


async def read_bounded_body(receive: Receive, headers: Headers) -> bytes | None:
    """Return the complete content, or None on disconnect. Never drain a rejected body."""
    declared = _declared_length(headers)
    encodings = headers.getlist("content-encoding")
    if encodings and (len(encodings) != 1 or encodings[0].lower() != "identity"):
        raise HTTPException(415)
    data = bytearray()
    try:
        with fail_after(RECEIVE_SECONDS):
            while True:
                # An immediately ready receiver (even endless empty events) must yield.
                await checkpoint()
                with fail_after(IDLE_SECONDS):
                    event = await receive()
                if event["type"] == "http.disconnect":
                    return None
                if event["type"] != "http.request":
                    raise HTTPException(400)
                chunk = event.get("body", b"")
                if len(chunk) > MAX_BODY_BYTES - len(data):
                    raise HTTPException(413)
                data.extend(chunk)
                if not event.get("more_body", False):
                    break
    except TimeoutError:
        raise HTTPException(408) from None
    if declared is not None and len(data) != declared:
        raise HTTPException(400)
    return bytes(data)


def _check_structure(text: str) -> None:
    # Bound containers and entries before creating a Python object graph.
    depth = entries = 0
    quoted = escaped = False
    for char in text:
        if escaped:
            escaped = False
        elif quoted and char == "\\":
            escaped = True
        elif char == '"':
            quoted = not quoted
        elif not quoted:
            if char in "[{":
                depth += 1
                entries += 1
            elif char in "]}":
                depth -= 1
            elif char == ",":
                entries += 1
            if not 0 <= depth <= 32 or entries > 1024:
                raise ValueError


def _unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError
    return fields


def _number(token: str) -> float:
    if len(token) > 128:
        raise ValueError
    value = float(token)
    if not math.isfinite(value):
        raise ValueError
    return value


def _check_json(body: bytes) -> None:
    # This precheck rejects ambiguous inputs that the default decoder accepts.
    # Discard its result before FastAPI applies the endpoint's normal schema.
    try:
        text = body.decode("utf-8")
        _check_structure(text)
        json.loads(text, object_pairs_hook=_unique_fields, parse_int=_number,
                   parse_float=_number, parse_constant=_number)
    except (ValueError, RecursionError):
        raise HTTPException(422) from None


class BoundedJSONRoute(APIRoute):
    """Opt in with APIRouter(route_class=BoundedJSONRoute). No upload parsing."""

    async def handle(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["method"] not in self.methods:
            await super().handle(scope, receive, send)
            return

        scope["headers"] = [(key.lower(), value) for key, value in scope["headers"]]
        headers = Headers(scope=scope)
        media = headers.getlist("content-type")
        if media and (len(media) != 1 or not _JSON_MEDIA.fullmatch(media[0])):
            raise HTTPException(415)

        body = await read_bounded_body(receive, headers)
        if body is None:
            return
        if body and not media:
            raise HTTPException(415)
        if body:
            _check_json(body)

        # Only the bounded bytes reach FastAPI. Preserve subsequent disconnects.
        async def replay() -> Message:
            nonlocal body
            if body is None:
                return await receive()
            content, body = body, None
            return {"type": "http.request", "body": content, "more_body": False}

        await super().handle(scope, replay, send)
