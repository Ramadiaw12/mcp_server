# 
from pydantic import BaseModel, Field


class ChatResponse(BaseModel):
    """Structure standardisée de la réponse de SAVIA."""

    thread_id: str
    answer: str
    category: str | None = None
    sources: list[str] = Field(default_factory=list)


class HealthResponse(BaseModel):
    """État du service API."""

    status: str
    service: str
