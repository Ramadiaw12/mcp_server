# Ici, le point essentiel est que les trois opérations utilisent get_for_guest(). Nous ne faisons jamais une recherche uniquement avec l'UUID : 
# nous vérifions aussi l'identifiant de la session invitée
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from config.database import get_db
from api.dependencies.guest import get_guest_session
from models.guest_session import GuestSession
from repositories.conversation_repository import ConversationRepository
from repositories.message_repository import MessageRepository
from schemas.conversation import (
    ConversationSummaryResponse,
    ConversationDetailResponse,
    ConversationMessageResponse,
)


router = APIRouter(
    prefix="/api/v1/conversations",
    tags=["Conversations"],
)


@router.get("", response_model=list[ConversationSummaryResponse])
def list_conversations(
    db: Session = Depends(get_db),
    guest: GuestSession = Depends(get_guest_session),
):
    repository = ConversationRepository(db)

    conversations = repository.list_for_guest(guest.id)

    return [
        ConversationSummaryResponse(
            id=conversation.id,
            title=conversation.title,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
            message_count=len(conversation.messages),
        )
        for conversation in conversations
    ]


@router.get(
    "/{conversation_id}",
    response_model=ConversationDetailResponse,
)
def get_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db),
    guest: GuestSession = Depends(get_guest_session),
):
    conversation_repository = ConversationRepository(db)
    message_repository = MessageRepository(db)

    conversation = conversation_repository.get_for_guest(
        conversation_id,
        guest.id,
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation introuvable.",
        )

    messages = message_repository.list_for_conversation(
        conversation_id
    )

    return ConversationDetailResponse(
        id=conversation.id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        messages=[
            ConversationMessageResponse.model_validate(message)
            for message in messages
        ],
    )


@router.delete(
    "/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db),
    guest: GuestSession = Depends(get_guest_session),
):
    repository = ConversationRepository(db)

    conversation = repository.get_for_guest(
        conversation_id,
        guest.id,
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation introuvable.",
        )

    repository.delete(conversation)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)