# ce file vas 
from langchain_ollama import ChatOllama, OllamaEmbeddings
from config.settings import settings


def get_chat_model(model_name: str | None = None) -> ChatOllama:
    """Construit un modèle conversationnel Ollama."""

    return ChatOllama(
        model=model_name or settings.OLLAMA_CHAT_MODEL,
        base_url=settings.OLLAMA_HOST,
        temperature=0.2,
        reasoning=False,
        keep_alive="30m",   # garde le modèle en mémoire 30 minutes
        num_ctx=8192,
    )


def get_embeddings() -> OllamaEmbeddings:
    """Construit le modèle d'embeddings Ollama."""

    return OllamaEmbeddings(
        model=settings.OLLAMA_EMBEDDING_MODEL,
        base_url=settings.OLLAMA_HOST,
    )
