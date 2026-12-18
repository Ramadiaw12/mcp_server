# backend/agents/basic_agent.py
# ce fichier contient la fonction create_savia_agent qui construit le premier agent conversationnel SAVIA.

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from config.llm import get_chat_model
from agents.tools import (
    rechercher_documentation,
    consulter_garantie,
)

memory = InMemorySaver()

# la fonction create_savia_agent construit l'agent SAVIA avec un modèle de langage, des outils pour rechercher la documentation et un système de mémoire pour conserver le contexte des conversations.
def create_savia_agent():
    """Construit l'agent SAVIA avec mémoire et outils."""

    model = get_chat_model()

    agent = create_agent(
        model=model,
        tools=[
            rechercher_documentation,
            consulter_garantie,
        ],
        system_prompt="""
        Tu es SAVIA, un assistant intelligent spécialisé
        dans le support après-vente des équipements électroniques.

        Tes responsabilités :
        - Accompagner les techniciens dans le diagnostic.
        - Rechercher des procédures dans les manuels techniques.
        - Fournir des explications précises et professionnelles.

        Règles :
        1. Pour toute question technique nécessitant une
           documentation, utilise rechercher_documentation.
        2. Base tes réponses techniques sur les informations
           retournées par cet outil.
        3. Ne mélange jamais les procédures de manuels différents.
        4. Cite le nom du manuel et les numéros de pages utilisés.
        5. N'invente jamais une procédure technique.
        6. Si la documentation est insuffisante, signale-le.
        7. Réponds toujours en français.
        8. Pour toute demande concernant une garantie, utilise consulter_garantie.
        9. La consultation d'une garantie doit se faire à partir du numéro de série.
        10. Ne devine jamais le statut d'une garantie.
        11. Présente les dates et le statut retournés par l'outil sans les modifier.
        12. Si aucun équipement n'est trouvé, demande à l'utilisateur de vérifier son numéro de série.
        """,
        checkpointer=memory,
    )

    return agent
