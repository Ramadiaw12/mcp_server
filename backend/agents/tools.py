# Avec ce fichier, nous avons deux fonctions super utiles pour notre assistant. La première, rechercher_documentation, permet de trouver des informations techniques dans les manuels SAVIA en fonction d'une question posée. Elle renvoie les passages pertinents du meilleur manuel trouvé. 
# La deuxième fonction, consulter_garantie, vérifie les informations de garantie d'un équipement à partir de son numéro de série et renvoie les détails si l'équipement est trouvé, ou un message approprié si le numéro de série est invalide ou si aucun équipement n'est trouvé. C'est comme avoir un assistant intelligent qui comprend le sens des mots et peut fournir des réponses précises et pertinentes.
from langchain.tools import tool

from retrieval.retriever import DocumentRetriever
import json
from repositories.warranty_repository import WarrantyRepository

warranty_repository = WarrantyRepository()


retriever = DocumentRetriever()

# Ici , nous avons la fonction rechercher_documentation qui est super utile pour trouver des informations techniques dans les manuels SAVIA en fonction d'une question posée. Elle renvoie les passages pertinents du meilleur manuel trouvé, ce qui est parfait pour les questions de diagnostic, de dépannage, de maintenance et de fonctionnement.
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

# Alors ici, nous avons la fonction consulter_garantie qui est super utile pour vérifier les informations de garantie d'un équipement à partir de son numéro de série. Elle renvoie les détails de la garantie si l'équipement est trouvé, ou un message approprié si le numéro de série est invalide ou si aucun équipement n'est trouvé. 
# C'est comme si tu avais un super assistant qui comprend le sens des mots et qui peut te donner les réponses les plus pertinentes 
@tool
def consulter_garantie(numero_serie: str) -> str:
    """
    Consulte les informations de garantie d'un équipement
    à partir de son numéro de série.
    À utiliser lorsqu'un utilisateur demande si un équipement
    est encore sous garantie ou souhaite connaître ses conditions.
    """
    if not numero_serie or not numero_serie.strip():
        return "Veuillez fournir un numéro de série valide."

    result = warranty_repository.get_by_serial_number(numero_serie)

    if result is None:
        return (
            f"Aucun équipement trouvé pour le numéro de série "
            f"{numero_serie.strip()}."
        )

    return json.dumps(result, ensure_ascii=False, indent=2)
