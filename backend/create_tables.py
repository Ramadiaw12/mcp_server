from config.database import Base, engine

# Charger les modèles pour les enregistrer dans Base.metadata
from models import DocumentChunk, Equipment, Warranty


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Tables SAVIA créées avec succès.")


if __name__ == "__main__":
    create_tables()