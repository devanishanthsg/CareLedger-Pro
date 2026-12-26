from fastapi import APIRouter

from app.api.v1 import health
from app.schemas.errors import ErrorResponse

router = APIRouter(
    responses={
        405: {"model": ErrorResponse, "description": "Method not allowed"},
        500: {"model": ErrorResponse, "description": "Internal error"},
    }
)
router.include_router(health.router)
