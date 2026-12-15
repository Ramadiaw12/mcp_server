from langchain_ollama import ChatOllama, OllamaEmbeddings

from config.settings import settings


def get_chat_model() -> ChatOllama:
    """
    Retourne le modèle conversationnel Qwen utilisé par les agents SAVIA.
    """
    return ChatOllama(
        model=settings.OLLAMA_CHAT_MODEL,
        base_url=settings.OLLAMA_HOST,
        temperature=0.2,
    )


def get_embeddings() -> OllamaEmbeddings:
    """
    Retourne le modèle chargé de vectoriser les documents et les questions.
    """
    return OllamaEmbeddings(
        model=settings.OLLAMA_EMBEDDING_MODEL,
        base_url=settings.OLLAMA_HOST,
    )
