<div align="center">

# 🛠️ SAV Copilot

### Système multi-agents pour automatiser le service après-vente d'un distributeur d'appareils électroniques

**Orchestrateur LangGraph · RAG multimodal agentique · Serveur MCP (streamable-http) · ChromaDB · n8n**

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-v1-1C3C3C)
![LangGraph](https://img.shields.io/badge/LangGraph-orchestrator-1C3C3C)
![MCP](https://img.shields.io/badge/MCP-streamable--http-6E56CF)
![ChromaDB](https://img.shields.io/badge/ChromaDB-vector%20store-FF6F00)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white)
![n8n](https://img.shields.io/badge/n8n-workflow-EA4B71)
![License](https://img.shields.io/badge/License-MIT-green)

[Démo](#-démo) · [Architecture](#-architecture) · [Démarrage rapide](#-démarrage-rapide) · [Déploiement](#-déploiement) · [Roadmap](#-roadmap)

</div>

---

## 🎯 Le problème

Le SAV d'un distributeur d'appareils électroniques reçoit deux grandes familles de demandes :

| Type de demande | Entrée | Besoin réel |
|---|---|---|
| 🔧 **Dépannage** | Une question + (optionnel) une **photo de l'écran** de l'appareil | Retrouver la bonne procédure **et la bonne figure** dans les manuels, puis répondre avec des **sources** |
| 🛡️ **Garantie** | Un **numéro de série** | Interroger un registre **en lecture seule** et statuer sur la couverture |

**SAV Copilot** automatise ces deux parcours avec un système multi-agents où chaque demande relève d'**une seule catégorie**, est traitée par **un agent spécialisé**, puis rendue à l'orchestrateur qui **termine dès qu'une réponse finale est disponible**.

---

## ✨ Points forts

- **Orchestrateur LangGraph** : routage par sortie structurée, handoff aller-retour, condition d'arrêt explicite sur `final_answer`.
- **RAG multimodal agentique** : recherche de **passages textuels et de figures** dans les manuels, puis génération d'une réponse **sourcée** (document, page, figure).
- **Outil distant via MCP** : `rag_multimodal` est publié par un serveur MCP et consommé par un client MCP en **streamable-http**. Le même serveur est utilisable depuis LangChain, LangGraph, n8n ou MCP Inspector.
- **Outil local en lecture seule** : `consulter_garantie` n'a aucun droit d'écriture sur le registre.
- **Production-minded** : middlewares (guardrails, gestion d'erreurs d'outils, human-in-the-loop, modèle/prompt dynamiques), mémoire de conversation, observabilité via LangGraph Studio.
- **Interface web légère** : HTML / CSS / JS vanilla, sans framework front, servie par FastAPI.

---

## 🏗️ Architecture

```mermaid
flowchart TD
    U([👤 Client<br/>web HTML/JS/CSS]) -->|question + photo ou n° de série| API[FastAPI]
    API --> ORCH{{🧭 Orchestrateur LangGraph}}

    ORCH -->|catégorie = dépannage| DOC[📚 Agent documentaire]
    ORCH -->|catégorie = garantie| GAR[🛡️ Agent garantie]

    DOC -->|client MCP · streamable-http| MCP[[🔌 Serveur MCP<br/>tool: rag_multimodal]]
    MCP --> RAG[🔎 Agent RAG<br/>passages + figures]
    RAG <--> pgvector[(pgvector<br/>texte + figures)]
    RAG -->|réponse sourcée| MCP

    GAR -->|outil local| TOOL[consulter_garantie]
    TOOL --> REG[(Registre garantie<br/>lecture seule)]

    DOC -->|rend la main| ORCH
    GAR -->|rend la main| ORCH
    ORCH -->|final_answer disponible| END([✅ Réponse finale])
```

### Cycle d'exécution

1. **Analyse** : l'orchestrateur classe la demande (`depannage` | `garantie`) via une sortie structurée (Pydantic).
2. **Délégation** : un `conditional_edge` envoie l'état vers l'agent spécialisé.
3. **Traitement** : l'agent appelle son outil (distant via MCP, ou local).
4. **Retour** : l'agent écrit `final_answer` dans l'état et **rend la main** à l'orchestrateur.
5. **Terminaison** : l'orchestrateur route vers `END` dès que `final_answer` est renseigné, sinon il re-délègue (avec garde-fou sur le nombre d'itérations).

### Pourquoi ces choix

| Décision | Justification |
|---|---|
| **MCP pour le RAG** | Découple la connaissance (manuels) des agents. Le RAG évolue et se déploie indépendamment, et devient réutilisable par d'autres clients (n8n, IDE, etc.). |
| **Outil local pour la garantie** | Latence minimale, surface d'attaque réduite, aucun besoin de partage inter-systèmes. |
| **Lecture seule sur le registre** | Principe du moindre privilège : un agent LLM ne doit jamais pouvoir modifier une donnée contractuelle. |
| **ChromaDB** | Simple à déployer (embarqué ou client/serveur), filtrage par métadonnées (page, produit, type = `text`/`figure`). |
| **Un seul agent par demande** | Prévisibilité, coût maîtrisé, traces lisibles. |

---

## 🧰 Stack technique

| Couche | Technologie |
|---|---|
| Langage | Python 3.11+ |
| Agents | LangChain (`create_agent`, middlewares) |
| Orchestration | LangGraph + LangGraph Studio |
| Protocole d'outils | MCP (FastMCP, `langchain-mcp-adapters`) en streamable-http |
| Base vectorielle | ChromaDB |
| LLM / embeddings | Au choix : modèle multimodal compatible (OpenAI, Anthropic, Ollama…) |
| Backend | FastAPI + Uvicorn |
| Frontend | HTML5 · CSS3 · JavaScript vanilla |
| Automatisation | n8n (agent consommant le serveur MCP) |
| Tests MCP | `@modelcontextprotocol/inspector` |

---

## 📁 Structure du dépôt

```text
sav-copilot/
├── README.md
├── pyproject.toml
├── .env.example
├── langgraph.json                 # config LangGraph Studio
├── docker-compose.yml
│
├── notebooks/                     # Parcours pédagogique (parties A → C)
│   ├── A1_agent_simple.ipynb
│   ├── A2_memoire.ipynb
│   ├── A3_tools_custom_et_predefinis.ipynb   # DuckDuckGo, Tavily, PythonREPL
│   ├── A4_middlewares.ipynb
│   ├── A5_agentic_rag_langchain.ipynb
│   ├── B1_langgraph_bases.ipynb
│   └── B2_agentic_rag_langgraph.ipynb
│
├── src/
│   ├── orchestrator/              # Graphe principal (partie D)
│   │   ├── graph.py
│   │   ├── state.py
│   │   └── router.py
│   ├── agents/
│   │   ├── doc_agent.py           # agent documentaire (client MCP)
│   │   └── warranty_agent.py      # agent garantie (outil local)
│   ├── tools/
│   │   └── consulter_garantie.py  # lecture seule
│   ├── mcp_server/
│   │   ├── server.py              # FastMCP, expose rag_multimodal (+ 2e tool)
│   │   └── rag_agent.py           # agent RAG multimodal
│   ├── ingestion/
│   │   ├── parse_manuals.py       # extraction texte + figures (PDF)
│   │   └── index_chroma.py        # indexation ChromaDB
│   ├── middlewares/               # dynamic_model, dynamic_prompt, guardrails...
│   └── api/
│       └── main.py                # FastAPI
│
├── web/                           # Frontend sans framework
│   ├── index.html
│   ├── styles.css
│   └── app.js
│
├── n8n/
│   └── sav_mcp_agent.json         # workflow exporté
│
├── data/
│   ├── manuals/                   # PDF des manuels
│   └── warranty.db                # registre (ouvert en read-only)
│
└── tests/
```

---

## 🚀 Démarrage rapide

### Prérequis

- Python **3.11+**
- Node.js **18+** (pour MCP Inspector)
- Une clé API LLM (ou Ollama en local)
- Docker (optionnel, recommandé pour le déploiement)

### Installation

```bash
git clone https://github.com/<votre-compte>/sav-copilot.git
cd sav-copilot

python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -e .

cp .env.example .env               # puis renseigner vos clés
```

### Variables d'environnement

```env
# LLM
OPENAI_API_KEY=...
# ou ANTHROPIC_API_KEY=...

# Outils de recherche (partie A)
TAVILY_API_KEY=...

# ChromaDB
CHROMA_HOST=localhost
CHROMA_PORT=8001
CHROMA_COLLECTION=manuals

# MCP
MCP_SERVER_URL=http://localhost:8000/mcp

# LangSmith (optionnel, traçage)
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=...
```

### 1) Ingérer les manuels dans ChromaDB

```bash
# Démarre ChromaDB en mode serveur
docker run -d -p 8001:8000 -v chroma_data:/chroma/chroma chromadb/chroma

# Parse les PDF (texte + figures) et indexe
python -m src.ingestion.parse_manuals --input data/manuals
python -m src.ingestion.index_chroma
```

Chaque élément est stocké avec ses métadonnées :

```json
{
  "type": "figure",
  "manual": "tv-x200",
  "page": 42,
  "caption": "Écran d'erreur E-17",
  "image_path": "figures/tv-x200_p42_f1.png"
}
```

### 2) Lancer le serveur MCP

```bash
python -m src.mcp_server.server    # écoute sur http://localhost:8000/mcp
```

### 3) Lancer l'API et l'interface web

```bash
uvicorn src.api.main:app --reload --port 8080
# Ouvrir http://localhost:8080
```

---

## 🔌 Serveur MCP

Le serveur expose deux outils (parties C et D) et se connecte via **streamable-http**.

```python
# src/mcp_server/server.py (extrait)
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("sav-mcp", stateless_http=True)

@mcp.tool()
async def rag_multimodal(question: str, image_b64: str | None = None) -> dict:
    """Recherche passages et figures dans les manuels et retourne une réponse sourcée."""
    ...

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
```

### Tester avec MCP Inspector

```bash
npx @modelcontextprotocol/inspector
# Transport : Streamable HTTP
# URL       : http://localhost:8000/mcp
```

Vous pouvez lister les outils, les appeler avec des arguments et inspecter les réponses brutes.

### Consommer le serveur depuis LangChain / LangGraph

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient({
    "sav": {"transport": "streamable_http", "url": "http://localhost:8000/mcp"}
})
tools = await client.get_tools()   # -> [rag_multimodal, ...]
```

### Consommer le serveur depuis n8n

1. Importer `n8n/sav_mcp_agent.json`.
2. Ajouter un nœud **AI Agent** + un nœud **MCP Client Tool**.
3. Renseigner l'endpoint `http://<hôte>:8000/mcp` avec le transport **HTTP Streamable**.
4. L'agent n8n découvre automatiquement les outils du serveur.

---

## 🧭 L'orchestrateur LangGraph

```python
# src/orchestrator/graph.py (extrait)
from typing import Literal, TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    question: str
    image_b64: str | None
    serial_number: str | None
    category: Literal["depannage", "garantie"] | None
    final_answer: str | None

builder = StateGraph(State)
builder.add_node("orchestrator", orchestrator_node)   # classe la demande
builder.add_node("doc_agent", doc_agent_node)         # -> rag_multimodal (MCP)
builder.add_node("warranty_agent", warranty_agent_node)  # -> consulter_garantie

builder.add_edge(START, "orchestrator")
builder.add_conditional_edges(
    "orchestrator",
    route,  # "doc_agent" | "warranty_agent" | END si final_answer
    {"doc_agent": "doc_agent", "warranty_agent": "warranty_agent", END: END},
)
builder.add_edge("doc_agent", "orchestrator")         # rend la main
builder.add_edge("warranty_agent", "orchestrator")    # rend la main

graph = builder.compile(checkpointer=checkpointer)
```

### Visualiser et déboguer avec LangGraph Studio

```bash
pip install -U "langgraph-cli[inmem]"
langgraph dev
```

Studio permet de voir le graphe, rejouer des états, inspecter chaque nœud et reprendre après interruption.

---

## 🛡️ Fiabilité & sécurité

| Mécanisme | Rôle |
|---|---|
| **Guardrails** | Filtrage des entrées/sorties (PII, contenu hors périmètre) |
| **Tool error handling** | Une erreur d'outil devient un message exploitable par l'agent, pas un crash |
| **Human-in-the-loop** | Validation humaine avant toute action sensible |
| **Lecture seule** | Registre ouvert avec `mode=ro` : aucune écriture possible, même en cas d'injection de prompt |
| **Réponses sourcées** | Chaque réponse cite manuel, page et figure |
| **Limite d'itérations** | Empêche les boucles orchestrateur ↔ agents |
| **Checkpointer** | Mémoire de conversation et reprise d'exécution |

---

## 🌐 Interface web

Interface **HTML / CSS / JS vanilla** :

- Saisie de la question, **upload de photo d'écran** (envoyée en base64).
- Saisie d'un numéro de série pour la garantie.
- Affichage de la réponse avec **sources et figures cliquables**.
- Streaming des étapes (routage → agent → outil → réponse) via Server-Sent Events.

```js
// web/app.js (extrait)
const res = await fetch("/api/ask", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ question, image_b64, serial_number }),
});
```

---

## ☁️ Déploiement

### Docker Compose

```yaml
services:
  chromadb:
    image: chromadb/chroma
    volumes: [chroma_data:/chroma/chroma]

  mcp-server:
    build: .
    command: python -m src.mcp_server.server
    env_file: .env
    depends_on: [chromadb]

  api:
    build: .
    command: uvicorn src.api.main:app --host 0.0.0.0 --port 8080
    env_file: .env
    ports: ["8080:8080"]
    depends_on: [mcp-server]

volumes:
  chroma_data:
```

```bash
docker compose up --build -d
```

### Recommandations production

- **HTTPS** devant l'API et le serveur MCP (reverse proxy Nginx ou Caddy).
- **Authentification** sur l'endpoint MCP (token / API key) dès qu'il est exposé publiquement.
- **Volume persistant** pour ChromaDB et sauvegardes planifiées.
- **Secrets** via le gestionnaire de secrets de la plateforme, jamais dans le dépôt.
- **Observabilité** : LangSmith ou OpenTelemetry pour tracer chaque exécution.
- **Montée en charge** : serveur MCP en `stateless_http=True` pour scaler horizontalement.

---

## 🎓 Parcours d'apprentissage inclus

Ce dépôt est aussi un **cours progressif** : chaque étape est un notebook autonome.

| Partie | Contenu |
|---|---|
| **A. LangChain** | Agent simple · mémoire · tools custom · DuckDuckGo, Tavily, PythonREPLTool · middlewares (`dynamic_model`, `dynamic_prompt`, tool error handling, guardrails, human-in-the-loop) · chatbot RAG agentique |
| **B. LangGraph** | Concepts de base (state, nodes, edges, checkpointers) · Agentic RAG · test avec LangGraph Studio · interface web |
| **C. MCP** | Serveur MCP à deux tools · test avec Inspector · agent LangChain/LangGraph en streamable-http · agent n8n |
| **D. Synthèse** | Système SAV multi-agents complet (ce projet) |

---

## ✅ Tests

```bash
pytest -q
```

- **Routage** : jeu de requêtes étiquetées → catégorie attendue.
- **Garantie** : numéros valides, inconnus, expirés, tentative d'écriture (doit échouer).
- **RAG** : la réponse cite au moins une source valide.
- **MCP** : appel de bout en bout via client MCP.

---

## 🗺️ Roadmap

- [ ] Évaluation automatique du RAG (fidélité, pertinence des sources)
- [ ] Reranking des passages et figures
- [ ] Authentification OAuth sur le serveur MCP
- [ ] Support multilingue (FR / EN / AR)
- [ ] Tableau de bord de suivi des demandes
- [ ] Nouveaux agents spécialisés (retours, SAV pièces détachées)

---

## 🤝 Contribuer

1. Forkez le dépôt
2. Créez une branche : `git checkout -b feat/ma-fonctionnalite`
3. Commitez : `git commit -m "feat: ..."`
4. Ouvrez une Pull Request

Les issues, idées et retours sont les bienvenus.

---

## 📄 Licence

Distribué sous licence **MIT**. Voir le fichier `LICENSE`.

---

<div align="center">

**Si ce projet vous est utile, laissez une ⭐ : cela aide énormément !**

Réalisé avec Python, LangChain, LangGraph, MCP et ChromaDB.

</div>