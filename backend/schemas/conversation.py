# Ces schémas définissent ce que l'API renvoie au frontend : une liste synthétique ou le détail complet d'une conversation
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ConversationMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    role: str
    content: str
    sources: list[str]
    created_at: datetime


class ConversationSummaryResponse(BaseModel):
    id: UUID
    title: str | None
    created_at: datetime
    updated_at: datetime
    message_count: int


class ConversationDetailResponse(BaseModel):
    id: UUID
    title: str | None
    created_at: datetime
    updated_at: datetime
    messages: list[ConversationMessageResponse]