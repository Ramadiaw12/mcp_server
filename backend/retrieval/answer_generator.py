# Avec ce fichier, on a la classe AnswerGenerator qui est super utile pour générer des réponses techniques à partir du contexte documentaire.
# Elle utilise un modèle de langage pour produire des réponses claires et professionnelles basées sur les extraits de documents récupérés. C'est comme si tu avais un super assistant qui comprend le sens des mots et qui peut te donner les réponses les plus pertinentes en un clin d'œil !
from config.llm import get_chat_model

# Alors là , nous avons la classe AnswerGenerator qui est super utile pour générer des réponses techniques à partir du contexte documentaire.
# Elle utilise un modèle de langage pour produire des réponses claires et professionnelles basées sur les
class AnswerGenerator:
    """Génère une réponse technique à partir du contexte documentaire."""

    def __init__(self):
        self.llm = get_chat_model()
    # la fonction generate, c'est le cœur de la classe AnswerGenerator. Elle prend une question et une liste de chunks de documents en entrée, et elle te renvoie une réponse technique basée sur ces informations. C'est comme si tu avais un super assistant qui comprend le sens des mots et qui peut te donner les réponses les plus pertinentes en rapide!
    def generate(self, question: str, chunks: list[dict]) -> str:
        if not chunks:
            return (
                "Je n'ai pas trouvé d'information suffisante "
                "dans la documentation SAVIA pour répondre."
            )

        # Construire le contexte à partir des passages retrouvés
        context_parts = []
        # on parcourt les chunks récupérés et on construit le contexte en ajoutant les informations pertinentes de chaque chunk. C'est comme si tu avais un super assistant qui comprend le sens des mots et qui peut te donner les réponses les plus pertinentes en un clin d'œil !
        for index, chunk in enumerate(chunks, start=1):
            context_parts.append(
                f"""
                PASSAGE {index}
                Page : {chunk['page_number']}
                Type : {chunk['content_type']}
                Contenu :
                {chunk['content'][:2500]}
                """
            )
        # ici, nous joignons tous les passages pour créer un contexte complet qui sera utilisé pour générer la réponse. C'est comme si tu avais un super assistant qui comprend le sens des mots et qui peut te donner les réponses les plus pertinentes 
        context = "\n".join(context_parts)

        document_name = chunks[0]["document_name"]
        # on definit
        prompt = f"""
            Tu es SAVIA, un assistant technique spécialisé dans le
            support après-vente des équipements électroniques.

            QUESTION DU TECHNICIEN :
            {question}

            MANUEL TECHNIQUE DE RÉFÉRENCE :
            {document_name}

            EXTRAITS DOCUMENTAIRES :
            {context}

            CONSIGNES :
            1. Réponds en français, de manière claire et professionnelle.
            2. Utilise exclusivement les informations des extraits fournis.
            3. Produis une seule réponse cohérente et structurée.
            4. Ne mélange pas les procédures d'autres manuels.
            5. Présente les étapes de diagnostic et de résolution dans
            un ordre logique lorsqu'elles sont documentées.
            6. Ne crée aucune manipulation technique qui n'apparaît pas
            dans les extraits.
            7. Si les informations sont insuffisantes, indique clairement
            ce qui manque au lieu d'inventer.
            8. Ne prétends pas qu'une réparation a réussi sans preuve.

            RÉPONSE :
            """
        # on appelle le modèle de langage avec le prompt construit pour générer la réponse technique. C'est comme si tu avais un super assistant qui comprend le sens des mots et qui peut te donner les réponses les plus pertinentes 
        response = self.llm.invoke(prompt)

        # on affiche des informations de débogage pour vérifier le type de réponse, le contenu, les arguments supplémentaires et les métadonnées de la réponse. C'est comme si tu avais un super assistant qui comprend le sens des mots et qui peut te donner les réponses les plus pertinentes 
        print("\n--- DEBUG QWEN ---")
        print("Type :", type(response))
        print("Content :", repr(response.content))
        print("Additional kwargs :", response.additional_kwargs)
        print("Response metadata :", response.response_metadata)
        print("--- FIN DEBUG ---\n")

        return response.content
