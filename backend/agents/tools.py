
from langchain.tools import tool

from retrieval.retriever import DocumentRetriever

retriever = DocumentRetriever()


@tool
def rechercher_documentation(question: str) -> str:
    """
    Recherche des informations techniques dans les manuels
    SAVIA. À utiliser pour les questions de diagnostic,
    de dépannage, de maintenance et de fonctionnement.
    """

    results = retriever.search(question, top_k=5)

    if not results:
        return "Aucune information pertinente trouvée."

    best_manual = results[0]["document_name"]

    # Conserver uniquement le meilleur manuel
    results = [
        result for result in results
        if result["document_name"] == best_manual
    ]

    passages = []

    for result in results:
        passages.append(
            f"Manuel : {result['document_name']}\n"
            f"Page : {result['page_number']}\n"
            f"Contenu : {result['content']}"
        )

    return "\n\n".join(passages)
