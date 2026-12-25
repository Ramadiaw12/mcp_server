
import re

from orchestrator.state import SAVIAState


WARRANTY_KEYWORDS = (
    "garantie",
    "sous garantie",
    "fin de garantie",
    "expiration garantie",
    "date de garantie",
    "couverture",
)

TECHNICAL_KEYWORDS = (
    "panne",
    "erreur",
    "code erreur",
    "bourrage",
    "papier",
    "impression",
    "imprimante",
    "photocopieur",
    "maintenance",
    "diagnostic",
    "dépannage",
    "scanner",
    "cartouche",
    "toner",
    "encre",
    "connexion",
    "configuration",
)


SERIAL_PATTERN = re.compile(
    r"(?:num[eé]ro\s+de\s+s[eé]rie|"
    r"serial(?:\s+number)?|"
    r"n[°o]\s*de\s+s[eé]rie|"
    r"\bSN)"
    r"\s*[:#\-]?\s*([A-Z0-9][A-Z0-9\-]{3,})",
    re.IGNORECASE,
)


def classify_request(question: str) -> dict:
    """Identifie la catégorie d'une demande SAVIA."""

    normalized_question = question.lower()

    serial_match = SERIAL_PATTERN.search(question)

    serial_number = (
        serial_match.group(1).strip()
        if serial_match
        else None
    )

    # Priorité à la consultation de garantie
    if (
        any(word in normalized_question for word in WARRANTY_KEYWORDS)
        or serial_number is not None
    ):
        return {
            "category": "warranty",
            "serial_number": serial_number,
        }

    # Demande de diagnostic ou de support technique
    if any(
        word in normalized_question
        for word in TECHNICAL_KEYWORDS
    ):
        return {
            "category": "technical",
            "serial_number": None,
        }

    return {
        "category": "general",
        "serial_number": None,
    }

# Ici
def route_after_classification(state: SAVIAState) -> str:
    """Détermine le prochain nœud après la classification."""

    category = state.get("category", "general")

    if category == "warranty":
        return "warranty"

    if category == "technical":
        return "retrieve"

    return "general"


def route_after_grading(state: SAVIAState) -> str:
    """Décide si les résultats sont suffisants ou s'il faut réessayer."""

    if state.get("retrieval_sufficient", False):
        return "generate"

    if state.get("retry_count", 0) < 1:
        return "rewrite"

    return "insufficient"
