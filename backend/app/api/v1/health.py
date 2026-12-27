from fastapi import APIRouter, Depends, Request, Response

from app.schemas.health import Liveness, Readiness

router = APIRouter(prefix="/health", tags=["Health"])


def core_ready(request: Request) -> bool:
    # FastAPI offloads synchronous dependencies to the worker pool.
    database = getattr(request.app.state, "database", None)
    return database is not None and database.ready()


def decide_readiness(core: bool, training: bool) -> Readiness:
    if not core:
        return Readiness(
            status="NOT_READY", core_api="NOT_READY", training="TEMPORARILY_UNAVAILABLE"
        )
    return Readiness(
        status="READY" if training else "DEGRADED",
        core_api="READY",
        training="READY" if training else "TEMPORARILY_UNAVAILABLE",
    )


@router.get("", summary="Check API liveness")
async def liveness() -> Liveness:
    return Liveness()


@router.get(
    "/ready",
    summary="Check core and training readiness",
    responses={503: {"model": Readiness, "description": "Core API unavailable"}},
)
async def readiness(response: Response, core: bool = Depends(core_ready)) -> Readiness:
    state = decide_readiness(core, training=False)
    if state.core_api == "NOT_READY":
        response.status_code = 503
    return state
