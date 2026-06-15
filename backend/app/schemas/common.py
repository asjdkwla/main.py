from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    services: dict


class ErrorResponse(BaseModel):
    code: str
    message: str
