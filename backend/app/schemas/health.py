"""Schemas for operational endpoints."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Payload of the liveness probe."""

    status: str
