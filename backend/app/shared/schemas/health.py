from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str


class MetricsResponse(BaseModel):
    service: str
    environment: str
    metrics: dict[str, str | int | float]

