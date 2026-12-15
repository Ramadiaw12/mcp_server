
# Avec ce fichier, nous initialisons la base de données PostgreSQL et créons les tables nécessaires pour notre application. 
# Nous utilisons SQLAlchemy pour interagir avec la base de données et créer les tables à partir des modèles définis dans le fichier models/document.py.
from sqlalchemy import text

from config.database import Base, engine
from models.document import DocumentChunk

# Là, nous définissons une fonction initialize_database qui crée l'extension pgvector si elle n'existe pas déjà, puis crée toutes les tables définies dans les modèles SQLAlchemy.
def initialize_database():
    with engine.begin() as connection:
        connection.execute(
            text("CREATE EXTENSION IF NOT EXISTS vector")
        )

    Base.metadata.create_all(bind=engine)

    print("Base de données initialisée.")
    print("Table document_chunks créée.")
    print("Index vectoriel HNSW créé.")


if __name__ == "__main__":
    initialize_database()
