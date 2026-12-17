
import json
from pathlib import Path

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import func, select

from config.database import engine
from models.document import DocumentChunk

INPUT_FILE = Path("documents/processed/embeddings.jsonl")
BATCH_SIZE = 64
EXPECTED_DIMENSIONS = 768

table = DocumentChunk.__table__


def import_embeddings():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Fichier introuvable : {INPUT_FILE}")

    inserted_total = 0
    skipped_total = 0
    batch = []
    processed = 0

    def insert_batch(records):
        nonlocal inserted_total, skipped_total

        if not records:
            return

        statement = insert(table).values(records)
        statement = statement.on_conflict_do_nothing(
            index_elements=["chunk_id"]
        )

        with engine.begin() as connection:
            result = connection.execute(statement)

        inserted = result.rowcount or 0
        inserted_total += inserted
        skipped_total += len(records) - inserted

    print("Début de l'importation SAVIA...")
    print(f"Fichier : {INPUT_FILE}")
    print(f"Taille des lots : {BATCH_SIZE}")

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            record = json.loads(line)

            embedding = record["embedding"]

            if len(embedding) != EXPECTED_DIMENSIONS:
                raise ValueError(
                    f"Dimension incorrecte ligne {line_number}: "
                    f"{len(embedding)}"
                )

            content = record.get("content", "").strip()
            if not content:
                continue

            batch.append({
                "chunk_id": record["chunk_id"],
                "document_name": record["document_name"],
                "source_path": record.get("source_path"),
                "page_number": record["page_number"],
                "content_type": record["content_type"],
                "chunk_index": record["chunk_index"],
                "content": content,
                "metadata": record.get("metadata") or {},
                "embedding": embedding,
            })

            if len(batch) >= BATCH_SIZE:
                insert_batch(batch)
                processed += len(batch)
                print(
                    f"Progression : {processed} "
                    f"| Insérés : {inserted_total} "
                    f"| Ignorés : {skipped_total}"
                )
                batch = []

    if batch:
        insert_batch(batch)
        processed += len(batch)

    with engine.connect() as connection:
        total_in_database = connection.execute(
            select(func.count()).select_from(table)
        ).scalar_one()

    print("\nImportation terminée.")
    print(f"Traités : {processed}")
    print(f"Nouveaux chunks : {inserted_total}")
    print(f"Déjà présents : {skipped_total}")
    print(f"Total dans PostgreSQL : {total_in_database}")


if __name__ == "__main__":
    import_embeddings()
