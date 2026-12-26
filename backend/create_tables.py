from config.database import Base, engine

# Importer tous les modèles pour les enregistrer dans Base.metadata
from models import (
    DocumentChunk,
    Equipment,
    Warranty,
    User,
    GuestSession,
    Conversation,
    Message,
)


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Tables SAVIA créées avec succès.")


if __name__ == "__main__":
    create_tables()