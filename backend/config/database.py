from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from config.settings import settings


# Moteur de connexion PostgreSQL
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    echo=False,
)

# Fabrique de sessions
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


def get_db():
    """Fournit une session DB et la ferme après utilisation."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_database_connection():
    """Vérifie la connexion à PostgreSQL et la disponibilité de pgvector."""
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
