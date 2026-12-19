# backend/agents/basic_agent.py
# ce fichier contient la fonction create_savia_agent qui construit le premier agent conversationnel SAVIA.
# C'est mon agent 

# backend/agents/basic_agent.py

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from config.llm import get_chat_model

from agents.tools import (
    rechercher_documentation,
    consulter_garantie,
)

from agents.predefined_tools import get_predefined_tools

from agents.middlewares.savia_middlewares import (
    get_savia_middlewares,
)


# Mémoire conversationnelle
memory = InMemorySaver()

# 
def create_savia_agent():
    """Construit l'agent SAVIA avec ses outils et middlewares."""

    model = get_chat_model()

    tools = [
        rechercher_documentation,
        consulter_garantie,
        *get_predefined_tools(),
    ]

    middleware = get_savia_middlewares()

    agent = create_agent(
        model=model,
        tools=tools,
        middleware=middleware,
        checkpointer=memory,
    )

    return agent
