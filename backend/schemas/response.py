
from pydantic import BaseModel, Field


class ChatResponse(BaseModel):
    """Réponse standardisée de l'assistant SAVIA."""

    thread_id: str = Field(
        description="Identifiant de la conversation."
    )

    answer: str = Field(
        description="Réponse générée par SAVIA."
    )

    category: str | None = Field(
        default=None,
        description="Catégorie de la demande : technical, warranty ou general."
    )

    sources: list[str] = Field(
        default_factory=list,
        description="Références des documents utilisés."
    )


class HealthResponse(BaseModel):
    """État du service API."""

    status: str
    service: str
