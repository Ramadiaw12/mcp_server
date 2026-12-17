# Avec ce fichier, on définit le modèle de données pour les chunks de documents, y compris leurs embeddings vectoriels.
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    UniqueConstraint,
    Index,
    func,
    JSON,
)
from pgvector.sqlalchemy import Vector

from config.database import Base
from config.settings import settings

# ALors là, on définit la classe DocumentChunk qui représente un chunk de document dans la base de données, avec ses attributs et contraintes
class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)

    # Identifiant stable du chunk d'origine
    chunk_id = Column(String(64), nullable=False, unique=True)

    # Informations sur le document
    document_name = Column(String(255), nullable=False)
    source_path = Column(String(500), nullable=True)

    # Position et type du contenu
    page_number = Column(Integer, nullable=False)
    content_type = Column(String(20), nullable=False)
    chunk_index = Column(Integer, nullable=False)

    # Contenu textuel et métadonnées
    content = Column(Text, nullable=False) # ici on stocke le contenu textuel du chunk
    chunk_metadata = Column("metadata", JSON, nullable=False, default=dict) # ici on stocke les métadonnées du chunk sous forme de JSON

    # Embedding 768 dimensions
    embedding = Column(
        Vector(settings.OLLAMA_EMBEDDING_DIMENSIONS),
        nullable=False,
    )

    # Timestamp de création du chunk
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Contraintes d'unicité et index pour optimiser les requêtes sur les embeddings
    __table_args__ = (
        UniqueConstraint(
            "document_name",
            "page_number",
            "content_type",
            "chunk_index",
            name="uq_document_page_type_chunk",
        ),
        Index(
            "ix_document_chunks_embedding",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
    )
