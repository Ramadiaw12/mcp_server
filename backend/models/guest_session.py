from uuid import uuid4

from sqlalchemy import Column, String, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from config.database import Base


class GuestSession(Base):
    __tablename__ = "guest_sessions"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    # Empreinte SHA-256 du jeton secret envoyé au navigateur.
    # Le jeton original ne sera jamais stocké en base.
    token_hash = Column(
        String(64),
        unique=True,
        nullable=False,
        index=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    last_seen_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False,
    )

    conversations = relationship(
        "Conversation",
        back_populates="guest_session",
        cascade="all, delete-orphan",
    )