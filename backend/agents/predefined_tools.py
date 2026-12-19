# Avec ce file, on a créé des fonction pour les recherches web . Avec travely or duckduckgo selon l'API:)
import os

from dotenv import load_dotenv
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_tavily import TavilySearch
from langchain_experimental.tools.python.tool import PythonREPLTool

load_dotenv()

# ALors là, 
python_repl_tool = PythonREPLTool(
    name="python_repl",
    description=(
        "Exécute du code Python. "
        "À utiliser uniquement pour les calculs et traitements "
        "nécessitant Python."
    ),
)

# Recherche Web gratuite, sans clé API
duckduckgo_tool = DuckDuckGoSearchRun()


# Recherche Web via Tavily
tavily_tool = None

if os.getenv("TAVILY_API_KEY"):
    tavily_tool = TavilySearch(
        max_results=5,
        topic="general",
        search_depth="basic",
        include_answer=True,
        include_raw_content=False,
    )

# alors là , la fonction 
def get_predefined_tools():
    """Retourne les outils Web disponibles."""

    tools = [
        duckduckgo_tool,
        python_repl_tool,
    ]

    if tavily_tool is not None:
        tools.append(tavily_tool)

    return tools