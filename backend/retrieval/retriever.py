# Ce fichier contient la classe DocumentRetriever qui permet de rechercher des chunks de documents techniques dans la base de données en utilisant des embeddings pour la recherche sémantique.
from typing import Any

from sqlalchemy import select

from config.database import SessionLocal
from config.llm import get_embeddings
from models.document import DocumentChunk

# ALors là , je vais te dire un truc de ouf ! Ce fichier, c'est la classe DocumentRetriever, et elle est super puissante pour faire des recherches sémantiques dans les documents techniques de SAVIA. 
# Elle utilise des embeddings pour trouver les chunks les plus pertinents par rapport à une question donnée. C'est comme si tu avais un super cerveau qui comprend le sens des mots et qui peut te donner les réponses les plus pertinentes en un clin d'œil !
class DocumentRetriever:
    """Recherche sémantique dans les documents techniques de SAVIA."""

    def __init__(self):
        self.embeddings = get_embeddings()
    # alors là , je vais te dire un truc de ouf ! Cette méthode search, c'est le cœur de la classe DocumentRetriever. 
    # Elle prend une question en entrée et elle te renvoie les chunks les plus pertinents de la base de données. C'est comme si tu avais un super assistant qui comprend le sens des mots et qui peut te donner les réponses les plus pertinentes en un clin d'œil !
    def search(
        self,
        question: str,
        top_k: int = 5,
        content_types: list[str] | None = None,
        document_name: str | None = None,
    ) -> list[dict[str, Any]]:
        """
        Recherche les chunks les plus pertinents pour une question.

        Args:
            question: Question posée par l'utilisateur.
            top_k: Nombre maximum de résultats.
            content_types: Types autorisés : text, table, image.

        Returns:
            Liste de chunks classés par similarité.
        """
        if not question or not question.strip():
            raise ValueError("La question ne peut pas être vide.")

        if top_k < 1:
            raise ValueError("top_k doit être supérieur ou égal à 1.")

        # 1. Transformer la question en embedding
        query_embedding = self.embeddings.embed_query(question)

        # 2. Calculer la distance cosinus
        distance = DocumentChunk.embedding.cosine_distance(
            query_embedding
        ).label("distance")

        # 3. Construire la requête PostgreSQL
        statement = (
            select(DocumentChunk, distance)
            .order_by(distance)
            .limit(top_k)
        )

        # Ici, on vérifie si l'utilisateur a spécifié des types de contenu autorisés. 
        # Si c'est le cas, on filtre les résultats pour ne garder que ceux qui correspondent à ces types. C'est comme si tu avais un super assistant qui comprend le sens des mots et qui peut te donner les réponses les plus pertinentes en un clin d'œil !    
        if content_types:
            allowed_types = {"text", "table", "image"}

            invalid_types = set(content_types) - allowed_types
            if invalid_types:
                raise ValueError(
                    f"Types de contenu invalides : {invalid_types}"
                )

            statement = statement.where(
                DocumentChunk.content_type.in_(content_types)
            )
        # Ici, on vérifie si l'utilisateur a spécifié un nom de document. 
        # Si c'est le cas, on filtre les résultats pour ne garder que ceux qui correspondent à ce nom. C'est comme si tu avais un super assistant qui comprend le sens des mots et qui peut te donner les réponses les plus pertinentes en un clin d'œil !
        if document_name:
            statement = statement.where(
                DocumentChunk.document_name == document_name
            )

        # 4. Exécuter la recherche
        with SessionLocal() as db:
            results = db.execute(statement).all()

        # 5. Préparer les résultats
        retrieved_chunks = []

        # Ici, on parcourt les résultats de la recherche et on calcule la similarité pour chaque chunk.
        # Ensuite, on prépare un dictionnaire avec toutes les informations pertinentes pour chaque chunk et on l'ajoute à la liste des résultats récupérés. C'est comme si tu avais un super assistant qui comprend le sens des mots et qui peut te donner les réponses les plus pertinentes en un clin d'œil !
        for chunk, cosine_distance in results:
            similarity = 1.0 - float(cosine_distance)

            retrieved_chunks.append({
                "chunk_id": chunk.chunk_id,
                "document_name": chunk.document_name,
                "source_path": chunk.source_path,
                "page_number": chunk.page_number,
                "content_type": chunk.content_type,
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
                "metadata": chunk.chunk_metadata,
                "similarity": round(similarity, 4),
            })

        return retrieved_chunks
