from pydantic import BaseModel, UUID4


class ErrorInfo(BaseModel):
    code: str
    message: str
    request_id: UUID4


class ErrorResponse(BaseModel):
    error: ErrorInfo
