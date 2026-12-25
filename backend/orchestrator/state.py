
from typing import Any, TypedDict


class SAVIAState(TypedDict, total=False):
    """État partagé entre les différents nœuds du workflow SAVIA."""

    # Demande initiale
    question: str

    # Classification
    category: str
    serial_number: str | None

    # Recherche documentaire
    retrieval_query: str
    retrieved_chunks: list[dict[str, Any]]
    best_document: str | None

    # Évaluation et boucle Agentic RAG
    retry_count: int
    retrieval_sufficient: bool
    best_similarity: float

    # Garantie
    warranty_result: dict[str, Any] | None

    # Réponse finale
    answer: str

    # Permet de transporter les références documentaires dans le workflow.
    sources: list[str]
