from typing import Literal

from pydantic import BaseModel


class Liveness(BaseModel):
    status: Literal["UP"] = "UP"


class Readiness(BaseModel):
    status: Literal["READY", "DEGRADED", "NOT_READY"]
    core_api: Literal["READY", "NOT_READY"]
    training: Literal["READY", "TEMPORARILY_UNAVAILABLE"]
