
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base

from config.settings import settings

# ici on définit la base de données SQLAlchemy en utilisant la classe declarative_base. Cela permet de créer des classes de modèles qui représentent les tables de la base de données.
Base = declarative_base()

# Là, nous créons l'engine SQLAlchemy en utilisant l'URL de la base de données PostgreSQL définie dans les paramètres. L'option pool_pre_ping=True permet de vérifier la connexion avant de l'utiliser, ce qui est utile pour éviter les erreurs de connexion. L'option echo=False désactive l'affichage des requêtes SQL dans la console.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    echo=False,
)

# Ici, nous définissons la session SQLAlchemy en utilisant sessionmaker. La session est utilisée pour interagir avec la base de données. Les options autoflush=False et autocommit=False sont définies pour contrôler le comportement de la session.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)

# ALors là, nous définissons une fonction get_db qui crée une session de base de données et la renvoie. Cette fonction est utilisée pour obtenir une session de base de données dans les routes FastAPI. La session est fermée automatiquement après utilisation grâce à l'utilisation du mot-clé yield et du bloc try/finally.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Cette fonction test_database_connection est utilisée pour tester la connexion à la base de données PostgreSQL et vérifier si l'extension pgvector est installée. Elle exécute une requête SQL pour obtenir la version de PostgreSQL et une autre requête pour obtenir la version de l'extension pgvector. Les résultats sont renvoyés sous forme de dictionnaire.
def test_database_connection():
    with engine.connect() as connection:
        version = connection.execute(
            text("SELECT version()")
        ).scalar_one()

        vector_version = connection.execute(
            text("""
                SELECT extversion
                FROM pg_extension
                WHERE extname = 'vector'
            """)
        ).scalar_one_or_none()

        return {
            "database": settings.POSTGRES_DB,
            "postgresql": version,
            "pgvector": vector_version,
        }
