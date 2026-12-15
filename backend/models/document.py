
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    UniqueConstraint,
    Index,
    func,
)
from pgvector.sqlalchemy import Vector

from config.database import Base
from config.settings import settings


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)

    # Informations sur le document d'origine
    document_name = Column(String(255), nullable=False)
    source_path = Column(String(500), nullable=True)

    # Position de l'extrait dans le document
    page_number = Column(Integer, nullable=False)
    chunk_index = Column(Integer, nullable=False)

    # Texte extrait du manuel
    content = Column(Text, nullable=False)

    # Vecteur produit par EmbeddingGemma
    embedding = Column(
        Vector(settings.OLLAMA_EMBEDDING_DIMENSIONS),
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "document_name",
            "page_number",
            "chunk_index",
            name="uq_document_page_chunk",
        ),
        Index(
            "ix_document_chunks_embedding",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
    )
