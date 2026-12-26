# Avec ce fichier, on a la classe AnswerGenerator qui est super utile pour générer des réponses techniques à partir du contexte documentaire.
# Elle utilise un modèle de langage pour produire des réponses claires et professionnelles basées sur les extraits de documents récupérés. C'est comme si tu avais un super assistant qui comprend le sens des mots et qui peut te donner les réponses les plus pertinentes en un clin d'œil !


# Alors là , nous avons la classe AnswerGenerator qui est super utile pour générer des réponses techniques à partir du contexte documentaire.
# Elle utilise un modèle de langage pour produire des réponses claires et professionnelles basées sur les
from config.llm import get_chat_model


class AnswerGenerator:
    """Génère une réponse technique fondée sur les manuels SAVIA."""

    def __init__(self):
        self.llm = get_chat_model()

    def generate(
        self,
        question: str,
        chunks: list[dict],
        history: list[dict[str, str]] | None = None,
    ) -> str:

        if not chunks:
            return (
                "Je n'ai pas trouvé d'information suffisante "
                "dans la documentation SAVIA pour répondre."
            )

        context_parts = []

        for index, chunk in enumerate(chunks, start=1):
            context_parts.append(
                f"""
                PASSAGE {index}
                Page : {chunk.get('page_number')}
                Type : {chunk.get('content_type')}
                Contenu :
                {chunk.get('content', '')[:2500]}
                """
            )

        context = "\n".join(context_parts)

        document_name = chunks[0]["document_name"]

        history = history or []

        history_text = "\n".join(
            f"{message['role']}: {message['content']}"
            for message in history[-8:]
        )

        if not history_text:
            history_text = "Aucun échange précédent."

        prompt = f"""
            Tu es SAVIA, un assistant technique spécialisé dans le
            support après-vente des équipements électroniques.

            HISTORIQUE DE LA CONVERSATION :
            {history_text}

            QUESTION ACTUELLE :
            {question}

            MANUEL TECHNIQUE DE RÉFÉRENCE :
            {document_name}

            EXTRAITS DOCUMENTAIRES :
            {context}

            CONSIGNES :
            1. Réponds en français, de manière claire et professionnelle.
            2. Utilise exclusivement les informations des extraits fournis
            pour les affirmations techniques.
            3. Utilise l'historique uniquement pour comprendre le contexte
            et les références de la question actuelle.
            4. Ne considère jamais une ancienne réponse de l'assistant
            comme une preuve documentaire.
            5. Ne mélange pas les procédures d'autres manuels.
            6. N'invente aucune manipulation technique.
            7. Si les extraits sont insuffisants, indique clairement
            les informations manquantes.
            8. Ne prétends pas qu'une réparation a réussi sans preuve.
            9. Si la question est ambiguë, demande une précision.

            RÉPONSE :
            """

        response = self.llm.invoke(prompt)

        content = response.content

        if isinstance(content, str):
            return content.strip()

        if isinstance(content, list):
            return "\n".join(
                item.get("text", str(item))
                if isinstance(item, dict)
                else str(item)
                for item in content
            ).strip()

        return str(content).strip()