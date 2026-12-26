
import os
from datetime import datetime, timezone

from fastapi import Depends, Request, Response
from sqlalchemy.orm import Session

from config.database import get_db
from models.guest_session import GuestSession
from services.guest_session_service import GuestSessionService


GUEST_COOKIE_NAME = "savia_guest"

COOKIE_SECURE = (
    os.getenv("COOKIE_SECURE", "false").lower() == "true"
)


def get_guest_session(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> GuestSession:
    """
    Récupère la session invitée du visiteur.
    Crée une nouvelle session si nécessaire.
    """

    raw_token = request.cookies.get(GUEST_COOKIE_NAME)

    service = GuestSessionService(db)

    try:
        guest_session = service.get_session(raw_token)

        if guest_session is None:
            guest_session, raw_token = service.create_session()

        db.commit()
        db.refresh(guest_session)

    except Exception:
        db.rollback()
        raise

    remaining_seconds = int(
        (guest_session.expires_at - datetime.now(timezone.utc)).total_seconds()
    )

    response.set_cookie(
        key=GUEST_COOKIE_NAME,
        value=raw_token,
        max_age=max(0, remaining_seconds),
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        path="/",
    )

    return guest_session