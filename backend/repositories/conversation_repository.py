# Ce repository devra toujours vérifier le propriétaire d'une conversation. On ne récupérera jamais une conversation uniquement avec son UUID
from uuid import UUID

from sqlalchemy import select, desc
from sqlalchemy.orm import Session

from models.conversation import Conversation


class ConversationRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_for_user(self, user_id: int, title: str | None = None):
        conversation = Conversation(
            user_id=user_id,
            guest_session_id=None,
            title=title,
        )

        self.db.add(conversation)
        self.db.flush()

        return conversation

    def create_for_guest(
        self,
        guest_session_id: UUID,
        title: str | None = None,
    ):
        conversation = Conversation(
            user_id=None,
            guest_session_id=guest_session_id,
            title=title,
        )

        self.db.add(conversation)
        self.db.flush()

        return conversation

    def get_for_user(self, conversation_id: UUID, user_id: int):
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id,
        )

        return self.db.execute(statement).scalar_one_or_none()

    def get_for_guest(
        self,
        conversation_id: UUID,
        guest_session_id: UUID,
    ):
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.guest_session_id == guest_session_id,
        )

        return self.db.execute(statement).scalar_one_or_none()

    def list_for_user(self, user_id: int):
        statement = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(desc(Conversation.updated_at))
        )

        return self.db.execute(statement).scalars().all()

    def list_for_guest(self, guest_session_id: UUID):
        statement = (
            select(Conversation)
            .where(Conversation.guest_session_id == guest_session_id)
            .order_by(desc(Conversation.updated_at))
        )

        return self.db.execute(statement).scalars().all()

    def delete(self, conversation: Conversation):
        self.db.delete(conversation)