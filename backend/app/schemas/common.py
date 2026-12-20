from pydantic import BaseModel, Field


class SuccessResponse[T](BaseModel):
    data: T
    message: str = "Success"


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: list[object] = Field(default_factory=list)


class ErrorResponse(BaseModel):
    error: ErrorDetail
