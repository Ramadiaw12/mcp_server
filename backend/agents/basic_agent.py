
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from config.llm import get_chat_model


# Mémoire des conversations
memory = InMemorySaver()


def create_savia_agent():
    """Construit le premier agent conversationnel SAVIA."""

    model = get_chat_model()

    agent = create_agent(
        model=model,
        tools=[],
        system_prompt="""
        Tu es SAVIA, un assistant intelligent spécialisé
        dans le support après-vente des équipements électroniques.

        Tu aides les techniciens à comprendre les problèmes
        techniques et à trouver des solutions.

        Réponds toujours en français, clairement et précisément.
        Si tu ne connais pas une information, dis-le honnêtement.
        """,
        checkpointer=memory,
    )

    return agent
