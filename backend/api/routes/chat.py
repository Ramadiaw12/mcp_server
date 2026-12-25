# 

from uuid import uuid4

from fastapi import APIRouter, HTTPException

from schemas.request import ChatRequest
from schemas.response import ChatResponse
from orchestrator.graph import invoke_savia


router = APIRouter(
    prefix="/api/v1",
    tags=["Chat"],
)


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Reçoit une question et transmet la demande
    à l'orchestrateur LangGraph.
    """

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
            sources=[],
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Une erreur interne est survenue dans SAVIA.",
        ) from error
