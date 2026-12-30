import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from config.database import get_db
from api.dependencies.guest import get_guest_session
from models.guest_session import GuestSession
from repositories.conversation_repository import ConversationRepository
from repositories.message_repository import MessageRepository
from schemas.request import ChatRequest
from schemas.response import ChatResponse
from orchestrator.graph import invoke_savia

# 
logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1",
    tags=["Chat"],
)


@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    guest: GuestSession = Depends(get_guest_session),
) -> ChatResponse:

    conversation_repository = ConversationRepository(db)
    message_repository = MessageRepository(db)

    try:
        # 1. Créer ou retrouver la conversation.
        if request.thread_id:
            try:
                conversation_id = UUID(request.thread_id)
            except ValueError as error:
                raise HTTPException(
                    status_code=400,
                    detail="Identifiant de conversation invalide.",
                ) from error

            conversation = conversation_repository.get_for_guest(
                conversation_id,
                guest.id,
            )

            if conversation is None:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation introuvable.",
                )

        else:
            conversation = conversation_repository.create_for_guest(
                guest_session_id=guest.id,
                title=request.question[:200],
            )

            db.flush()
            conversation_id = conversation.id

                # 2. Charger les derniers échanges avant la nouvelle question.
        previous_messages = message_repository.get_last_messages(
            conversation_id,
            limit=8,
        )

        history = [
            {
                "role": message.role,
                "content": message.content,
            }
            for message in previous_messages
        ]

        # 3. Enregistrer la nouvelle question.
        message_repository.create(
            conversation_id=conversation_id,
            role="user",
            content=request.question,
        )

        
        # 4. Appeler LangGraph avec le même identifiant
        # et le contexte récupéré depuis PostgreSQL.
        result = invoke_savia(
            question=request.question,
            thread_id=str(conversation_id),
            history=history,
        )

        # 5. Récupérer et valider la réponse.
        answer = result.get("answer")
        sources = result.get("sources", [])

        if not answer:
            raise RuntimeError(
                "SAVIA n'a pas généré de réponse exploitable."
            )

        # 6. Enregistrer la réponse de SAVIA.
        message_repository.create(
            conversation_id=conversation_id,
            role="assistant",
            content=answer,
            sources=sources,
        )

        # 7. Valider les changements en base de données.
        db.commit()

        return ChatResponse(
            thread_id=str(conversation_id),
            answer=answer,
            category=result.get("category"),
            sources=sources,
        )


    except HTTPException:
        db.rollback()
        raise

    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        db.rollback()

        logger.exception(
            "Erreur pendant le traitement d'une conversation SAVIA."
        )

        raise HTTPException(
            status_code=500,
            detail="Une erreur interne est survenue pendant le traitement.",
        ) from error