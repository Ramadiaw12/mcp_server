# file pour créer le 
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from orchestrator.state import SAVIAState
from orchestrator.router import (
    classify_request,
    route_after_classification,
    route_after_grading,
)

from retrieval.retriever import DocumentRetriever
from retrieval.answer_generator import AnswerGenerator
from repositories.warranty_repository import WarrantyRepository
from config.llm import get_chat_model


# 
# INITIALISATION DES COMPOSANTS
# 

retriever = DocumentRetriever()
answer_generator = AnswerGenerator()
warranty_repository = WarrantyRepository()
chat_model = get_chat_model()

# Seuil initial à calibrer avec les résultats réels.
MIN_SIMILARITY = 0.45

# Une seule nouvelle recherche autorisée.
MAX_RETRIES = 1

# Mémoire conversationnelle locale.
memory = InMemorySaver()


# UTILITAIRE
# 
# Alors là avec la fonction , 
def extract_content(response) -> str:
    """Récupère proprement le contenu d'une réponse du LLM."""

    content = response.content

    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):
        return "\n".join(
            str(item.get("text", item))
            if isinstance(item, dict)
            else str(item)
            for item in content
        ).strip()

    return str(content).strip()


# 
# NODE 1 : CLASSIFICATION
# 
# Cela donne au moteur de recherche un contexte supplémentaire lorsqu'il traite une question de suivi
def classify_node(state: SAVIAState) -> dict:
    """Analyse la demande et identifie sa catégorie."""

    question = state["question"]

    classification = classify_request(question)

    history = state.get("conversation_history", [])

    history_text = "\n".join(
        f"{message['role']}: {message['content']}"
        for message in history[-8:]
    )

    prompt = f"""
    Tu es SAVIA, un assistant de support après-vente.

    HISTORIQUE :
    {history_text or "Aucun échange précédent."}

    QUESTION ACTUELLE :
    {state['question']}

    Réponds en français.
    Utilise l'historique pour comprendre le contexte.
    Ne prétends jamais avoir consulté une documentation
    ou une base de données si ce n'est pas le cas.
    Si une information technique manque, demande une précision.
    """

    previous_user_questions = [
        message["content"]
        for message in history
        if message.get("role") == "user"
    ]

    retrieval_query = question

    if previous_user_questions:
        retrieval_query = (
            f"Contexte de la demande précédente : "
            f"{previous_user_questions[-1]}\n"
            f"Question actuelle : {question}"
        )

    return {
        "category": classification["category"],
        "serial_number": classification["serial_number"],
        "retry_count": 0,
        "retrieval_query": retrieval_query,
    }


# 
# NODE 2 : CONSULTATION DE GARANTIE
# 

def warranty_node(state: SAVIAState) -> dict:
    """Consulte la garantie à partir du numéro de série."""

    serial_number = state.get("serial_number")

    if not serial_number:
        return {
            "answer": (
                "Pour consulter la garantie de votre équipement, "
                "veuillez fournir son numéro de série."
            )
        }

    result = warranty_repository.get_by_serial_number(
        serial_number
    )

    if result is None:
        return {
            "warranty_result": None,
            "answer": (
                f"Aucun équipement n'a été trouvé pour le "
                f"numéro de série {serial_number}."
            ),
        }

    status_labels = {
        "valid": "Valide",
        "expired": "Expirée",
        "not_started": "Pas encore commencée",
    }

    lines = [
        "Informations de l'équipement :",
        f"- Numéro de série : {result['serial_number']}",
        f"- Marque : {result['brand']}",
        f"- Modèle : {result['model']}",
        f"- Type : {result['product_type']}",
        "",
        "Informations sur les garanties :",
    ]

    warranties = result.get("warranties", [])

    if not warranties:
        lines.append("Aucune garantie enregistrée.")
    else:
        for warranty in warranties:
            status = status_labels.get(
                warranty["status"],
                warranty["status"],
            )

            lines.extend([
                "",
                f"Référence : {warranty['reference']}",
                f"Type : {warranty['warranty_type']}",
                f"Début : {warranty['start_date']}",
                f"Fin : {warranty['end_date']}",
                f"Statut : {status}",
                f"Conditions : {warranty['terms']}",
            ])

    return {
        "warranty_result": result,
        "answer": "\n".join(lines),
    }


# 
# NODE 3 : RECHERCHE DOCUMENTAIRE
# 

def retrieve_node(state: SAVIAState) -> dict:
    """Recherche les passages pertinents dans les manuels SAVIA."""

    question = state["question"]
    retrieval_query = state.get("retrieval_query") or question

    results = retriever.search(
        retrieval_query,
        top_k=5,
    )

    if not results:
        return {
            "retrieved_chunks": [],
            "best_document": None,
        }

    # Garder uniquement les passages du meilleur manuel.
    best_document = results[0]["document_name"]

    filtered_results = [
        result
        for result in results
        if result["document_name"] == best_document
    ]

    return {
        "retrieved_chunks": filtered_results,
        "best_document": best_document,
    }


# 
# NODE 4 : ÉVALUATION DES RÉSULTATS
# 

def grade_node(state: SAVIAState) -> dict:
    """Évalue les résultats de la recherche documentaire."""

    chunks = state.get("retrieved_chunks", [])

    if not chunks:
        return {
            "retrieval_sufficient": False,
            "best_similarity": 0.0,
        }

    best_similarity = max(
        chunk["similarity"]
        for chunk in chunks
    )

    sufficient = best_similarity >= MIN_SIMILARITY

    return {
        "retrieval_sufficient": sufficient,
        "best_similarity": best_similarity,
    }


# 
# NODE 5 : REFORMULATION DE LA QUESTION
# 

def rewrite_node(state: SAVIAState) -> dict:
    """Reformule la requête avant une nouvelle recherche."""

    question = state["question"]

    rewritten_query = (
        f"{question} "
        "diagnostic technique, dépannage, "
        "causes possibles et procédure de résolution"
    )

    return {
        "retrieval_query": rewritten_query,
        "retry_count": state.get("retry_count", 0) + 1,
    }


# 
# NODE 6 : GÉNÉRATION DE LA RÉPONSE TECHNIQUE
# 


def generate_node(state: SAVIAState) -> dict:
    """Génère une réponse à partir des extraits documentaires."""

    chunks = state.get("retrieved_chunks", [])

    if not chunks:
        return {
            "answer": (
                "Je n'ai pas trouvé d'informations suffisantes "
                "dans la documentation SAVIA."
            ),
            "sources": [],
        }

    question = state["question"]

    response = answer_generator.generate(
        question,
        chunks,
        history=state.get("conversation_history", []),
    )

    if not isinstance(response, str):
        response = str(response)

    response = response.strip()

    if not response:
        response = (
            "La documentation a fourni des passages pertinents, "
            "mais je n'ai pas pu générer une réponse exploitable. "
            "Une vérification manuelle des extraits est nécessaire."
        )

    # Construire les références documentaires.
    sources = sorted({
        f"{chunk['document_name']} - page {chunk['page_number']}"
        for chunk in chunks
        if chunk.get("document_name") is not None
        and chunk.get("page_number") is not None
    })

    # Ajouter les sources à la réponse.
    if sources:
        response += "\n\nSources documentaires :\n"
        response += "\n".join(f"- {source}" for source in sources)

    return {
        "answer": response,
        "sources": sources,
    }

# ==========================================================
# NODE 7 : DOCUMENTATION INSUFFISANTE
# ==========================================================

def insufficient_node(state: SAVIAState) -> dict:
    """Répond lorsque les recherches n'ont pas donné de résultats suffisants."""

    return {
        "answer": (
            "Je n'ai pas trouvé suffisamment d'informations "
            "fiables dans les manuels SAVIA pour répondre "
            "avec certitude à cette question. "
            "Veuillez préciser le modèle de l'équipement, "
            "le code d'erreur ou les symptômes observés."
        )
    }


# ==========================================================
# NODE 8 : DEMANDE GÉNÉRALE
# ==========================================================

def general_node(state: SAVIAState) -> dict:
    """Traite les demandes générales qui ne nécessitent pas le RAG."""

    prompt = f"""
    Tu es SAVIA, un assistant de support après-vente.

    Réponds en français à la demande suivante :
    {state['question']}

    Si la demande concerne un diagnostic technique précis,
    invite l'utilisateur à préciser son équipement et son problème.

    Ne prétends jamais avoir consulté une documentation
    ou une base de données si ce n'est pas le cas.
    """

    response = chat_model.invoke(prompt)

    return {
        "answer": extract_content(response),
    }


# ==========================================================
# CONSTRUCTION DU GRAPHE
# ==========================================================

builder = StateGraph(SAVIAState)


# Enregistrement des nœuds.
builder.add_node("classify", classify_node)
builder.add_node("warranty", warranty_node)
builder.add_node("retrieve", retrieve_node)
builder.add_node("grade", grade_node)
builder.add_node("rewrite", rewrite_node)
builder.add_node("generate", generate_node)
builder.add_node("insufficient", insufficient_node)
builder.add_node("general", general_node)


# Point d'entrée.
builder.add_edge(START, "classify")


# Routage après classification.
builder.add_conditional_edges(
    "classify",
    route_after_classification,
    {
        "warranty": "warranty",
        "retrieve": "retrieve",
        "general": "general",
    },
)


# Workflow Agentic RAG.
builder.add_edge("retrieve", "grade")

builder.add_conditional_edges(
    "grade",
    route_after_grading,
    {
        "generate": "generate",
        "rewrite": "rewrite",
        "insufficient": "insufficient",
    },
)

# Une nouvelle recherche après reformulation.
builder.add_edge("rewrite", "retrieve")


# Fin des branches.
builder.add_edge("generate", END)
builder.add_edge("insufficient", END)
builder.add_edge("warranty", END)
builder.add_edge("general", END)


# Compilation avec mémoire conversationnelle.
savia_graph = builder.compile(
    checkpointer=memory
)


# ==========================================================
# FONCTION D'UTILISATION DU GRAPHE
# ==========================================================

def invoke_savia(
    question: str,
    thread_id: str,
    history: list[dict[str, str]] | None = None,
) -> dict:
    """Exécute le workflow SAVIA pour une conversation donnée."""

    if not question or not question.strip():
        raise ValueError("La question ne peut pas être vide.")

    if not thread_id or not thread_id.strip():
        raise ValueError("Un thread_id est nécessaire.")

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    return savia_graph.invoke(
        {
            "question": question.strip(),
            "conversation_history": history or [],
        },
        config=config,
    )
