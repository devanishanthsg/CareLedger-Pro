from fastapi import APIRouter, Depends, Response

from app.schemas.health import Liveness, Readiness

router = APIRouter(prefix="/health", tags=["Health"])


async def core_ready() -> bool:
    # N01 serves requests without external dependencies.
    return True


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
