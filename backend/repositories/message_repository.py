# conserve les contexts des conversations

from uuid import UUID

from sqlalchemy import select, update, func
from sqlalchemy.orm import Session

from models.message import Message
from models.conversation import Conversation


class MessageRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        conversation_id: UUID,
        role: str,
        content: str,
        sources: list | None = None,
    ) -> Message:
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            sources=sources or [],
        )

        self.db.add(message)

        self.db.execute(
            update(Conversation)
            .where(Conversation.id == conversation_id)
            .values(updated_at=func.now())
        )

        self.db.flush()
        return message

    def list_for_conversation(
        self,
        conversation_id: UUID,
    ) -> list[Message]:
        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc(), Message.id.asc())
        )

        return self.db.execute(statement).scalars().all()

    def get_last_messages(
        self,
        conversation_id: UUID,
        limit: int = 10,
    ) -> list[Message]:
        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc(), Message.id.desc())
            .limit(limit)
        )

        messages = self.db.execute(statement).scalars().all()
        return list(reversed(messages))