
import logging
from uuid import uuid4

from fastapi import APIRouter, HTTPException

from schemas.request import ChatRequest
from schemas.response import ChatResponse
from orchestrator.graph import invoke_savia
from orchestrator.graph import invoke_savia, savia_graph


logger = logging.getLogger("savia.api")

router = APIRouter(
    prefix="/api/v1",
    tags=["Chat"],
)


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """Transmet une question à l'orchestrateur SAVIA."""

    thread_id = request.thread_id or str(uuid4())

    try:
        result = invoke_savia(
            question=request.question,
            thread_id=thread_id,
        )

        return ChatResponse(
            thread_id=thread_id,
            answer=result.get("answer", ""),
            category=result.get("category"),
            sources=result.get("sources", []),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception:
        logger.exception(
            "Erreur pendant le traitement de la conversation %s",
            thread_id,
        )

        raise HTTPException(
            status_code=500,
            detail="Une erreur interne est survenue dans SAVIA.",
        ) from None

#
@router.get("/conversations/{thread_id}")
def get_conversation(thread_id: str):
    """Récupère le dernier état enregistré d'une conversation."""

    try:
        config = {
            "configurable": {
                "thread_id": thread_id,
            }
        }

        snapshot = savia_graph.get_state(config)

        if not snapshot.values:
            raise HTTPException(
                status_code=404,
                detail="Conversation introuvable.",
            )

        state = snapshot.values

        return {
            "thread_id": thread_id,
            "question": state.get("question"),
            "answer": state.get("answer"),
            "category": state.get("category"),
            "sources": state.get("sources", []),
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Impossible de récupérer la conversation %s",
            thread_id,
        )
        raise HTTPException(
            status_code=500,
            detail="Impossible de récupérer cette conversation.",
        ) from None