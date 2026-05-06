from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    version: str
    database: str


class HealthDetailResponse(BaseModel):
    status: str
    version: str
    database: str
    message: str | None = None
