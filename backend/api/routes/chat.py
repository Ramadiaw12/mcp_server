
import logging
from uuid import uuid4

from fastapi import APIRouter, HTTPException

from schemas.request import ChatRequest
from schemas.response import ChatResponse
from orchestrator.graph import invoke_savia


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1",
    tags=["Chat"],
)


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """
    Reçoit une question, appelle l'orchestrateur
    SAVIA et retourne une réponse structurée.
    """

    thread_id = request.thread_id or str(uuid4())

    try:
        result = invoke_savia(
            question=request.question,
            thread_id=thread_id,
        )

        answer = result.get("answer")

        if not answer:
            raise RuntimeError(
                "L'orchestrateur n'a retourné aucune réponse."
            )

        return ChatResponse(
            thread_id=thread_id,
            answer=answer,
            category=result.get("category"),
            sources=result.get("sources", []),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        logger.exception(
            "Erreur pendant le traitement d'une requête SAVIA."
        )

        raise HTTPException(
            status_code=500,
            detail="Une erreur interne est survenue pendant le traitement.",
        ) from error
