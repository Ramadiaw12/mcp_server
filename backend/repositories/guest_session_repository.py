from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from models.guest_session import GuestSession


class GuestSessionRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        token_hash: str,
        expires_at: datetime,
    ):
        session = GuestSession(
            token_hash=token_hash,
            expires_at=expires_at,
        )

        self.db.add(session)
        self.db.flush()

        return session

    def get_by_token_hash(self, token_hash: str):
        statement = select(GuestSession).where(
            GuestSession.token_hash == token_hash
        )

        return self.db.execute(statement).scalar_one_or_none()

    def update_last_seen(self, session_id: UUID):
        session = self.db.get(GuestSession, session_id)

        if session is not None:
            session.last_seen_at = datetime.now().astimezone()
            self.db.flush()

        return session

    def delete(self, session: GuestSession):
        self.db.delete(session)
        self.db.flush()