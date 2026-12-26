import hashlib
import secrets

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from models.guest_session import GuestSession
from repositories.guest_session_repository import GuestSessionRepository


class GuestSessionService:
    SESSION_DURATION_DAYS = 30

    def __init__(self, db: Session):
        self.db = db
        self.repository = GuestSessionRepository(db)

    @staticmethod
    def _hash_token(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    def create_session(self) -> tuple[GuestSession, str]:
        # Jeton secret aléatoire destiné au cookie du navigateur.
        raw_token = secrets.token_urlsafe(32)

        # Seule son empreinte sera enregistrée en base.
        token_hash = self._hash_token(raw_token)

        expires_at = datetime.now(timezone.utc) + timedelta(
            days=self.SESSION_DURATION_DAYS
        )

        guest_session = self.repository.create(
            token_hash=token_hash,
            expires_at=expires_at,
        )

        return guest_session, raw_token

    def get_session(self, raw_token: str | None) -> GuestSession | None:
        if not raw_token:
            return None

        token_hash = self._hash_token(raw_token)

        guest_session = self.repository.get_by_token_hash(token_hash)

        if guest_session is None:
            return None

        now = datetime.now(timezone.utc)

        if guest_session.expires_at <= now:
            self.repository.delete(guest_session)
            return None

        self.repository.update_last_seen(guest_session.id)

        return guest_session