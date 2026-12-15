import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import URL

# Chemin absolu vers backend/.env
BASE_DIR = Path(__file__).resolve().parents[1]
ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE)


class Settings:
    # PostgreSQL
    POSTGRES_DB = os.getenv("POSTGRES_DB", "savia_db")
    POSTGRES_USER = os.getenv("POSTGRES_USER", "savia_user")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
    POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5433"))

    # Ollama
    OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11435")
    OLLAMA_CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "qwen3.5:4b")
    OLLAMA_EMBEDDING_MODEL = os.getenv(
        "OLLAMA_EMBEDDING_MODEL",
        "embeddinggemma-2:latest",
    )
    OLLAMA_EMBEDDING_DIMENSIONS = int(
        os.getenv("OLLAMA_EMBEDDING_DIMENSIONS", "768")
    )

    @property
    def database_url(self):
        if not self.POSTGRES_PASSWORD:
            raise RuntimeError(
                "POSTGRES_PASSWORD est absent du fichier backend/.env"
            )

        return URL.create(
            drivername="postgresql+psycopg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_HOST,
            port=self.POSTGRES_PORT,
            database=self.POSTGRES_DB,
        )


settings = Settings()
