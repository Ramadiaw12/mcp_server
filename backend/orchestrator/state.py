from typing import Any, TypedDict


class SAVIAState(TypedDict, total=False):
    question: str

    # Historique récent de la conversation.
    conversation_history: list[dict[str, str]]

    category: str
    serial_number: str | None

    retrieval_query: str
    retrieved_chunks: list[dict[str, Any]]
    best_document: str | None

    retry_count: int
    retrieval_sufficient: bool
    best_similarity: float

    warranty_result: dict[str, Any] | None

    answer: str
    sources: list[str]