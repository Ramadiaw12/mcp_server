# ce file est utilisé pour découper les pages extraites en chunks de texte, tableaux et références aux images.
from pathlib import Path
import json
import hashlib
import re
import unicodedata

# on definit ici les chemins de base pour les fichiers de données et de sortie
BASE_DIR = Path(__file__).resolve().parents[1]
# alors là, on définit les chemins pour les fichiers de données et de sortie
DATA_DIR = BASE_DIR / "documents" / "extracted" / "data"
IMAGES_DIR = BASE_DIR / "documents" / "extracted" / "images"

OUTPUT_DIR = BASE_DIR / "documents" / "processed"
# on définit la taille des chunks et le chevauchement entre eux
CHUNK_SIZE = 1200
CHUNK_OVERLAP = 150

# on définit une fonction pour normaliser le texte extrait des PDF
def normalize_text(text: str) -> str:
    """Nettoie les caractères et espaces issus des PDF."""
    # Normalise les caractères Unicode
    text = unicodedata.normalize("NFC", text)

    # Supprime les caractères de césure conditionnelle
    text = text.replace("\u00ad", "")

    # Supprime les caractères de contrôle inutiles
    text = "".join(
        char for char in text
        if char in "\n\t" or unicodedata.category(char)[0] != "C"
    )

    # Répare les mots coupés en fin de ligne
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", text)

    # Normalise les espaces
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def split_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[str]:
    """Découpe un texte en conservant un chevauchement."""

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        # Cherche une limite de phrase ou de paragraphe
        if end < len(text):
            boundary = max(
                text.rfind("\n", start, end),
                text.rfind(". ", start, end),
                text.rfind("; ", start, end),
            )

            if boundary > start + chunk_size // 2:
                end = boundary + 1

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        next_start = max(start + 1, end - overlap)

        # Évite de commencer au milieu d'un mot
        while (
            next_start < len(text)
            and not text[next_start].isspace()
        ):
            next_start += 1

        start = next_start

    return chunks


def format_table(rows: list) -> str:
    """Transforme un tableau en texte lisible."""

    formatted_rows = []

    for row in rows:
        if not row:
            continue

        cells = [
            normalize_text(str(cell or ""))
            for cell in row
        ]

        formatted_rows.append(
            " | ".join(cells)
        )

    return "\n".join(formatted_rows)

# on définit une fonction pour créer un identifiant unique pour chaque chunk
def make_chunk_id(
    document_name: str,
    page_number: int,
    content_type: str,
    index: int,
    content: str,
) -> str:
    """Construit un identifiant stable pour chaque chunk."""

    raw = (
        f"{document_name}|{page_number}|"
        f"{content_type}|{index}|{content}"
    )

    return hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()

# on définit une fonction pour créer un chunk avec ses métadonnées
def create_chunk(
    document_name: str,
    source_path: str,
    page_number: int,
    content_type: str,
    index: int,
    content: str,
    metadata: dict | None = None,
) -> dict:

    chunk_id = make_chunk_id(
        document_name,
        page_number,
        content_type,
        index,
        content,
    )

    return {
        "chunk_id": chunk_id,
        "document_name": document_name,
        "source_path": source_path,
        "page_number": page_number,
        "content_type": content_type,
        "chunk_index": index,
        "content": content,
        "metadata": metadata or {},
    }

# on definit une fonction pour traiter une page et créer les chunks correspondants
def process_page(page: dict) -> list[dict]:
    """Crée les chunks textuels, tabulaires et les références images."""

    chunks = []

    document_name = page["document_name"]
    source_path = page["source_path"]
    page_number = page["page_number"]

    # 1. Chunks de texte
    text = normalize_text(page.get("content", ""))

    for index, part in enumerate(split_text(text)):
        chunks.append(
            create_chunk(
                document_name,
                source_path,
                page_number,
                "text",
                index,
                part,
            )
        )

    # 2. Chunks de tableaux
    for index, table in enumerate(page.get("tables", [])):

        table_text = format_table(table.get("rows", []))

        if not table_text:
            continue

        chunks.append(
            create_chunk(
                document_name,
                source_path,
                page_number,
                "table",
                index,
                table_text,
                metadata={
                    "table_index": table.get("table_index", index + 1)
                },
            )
        )

    # 3. Références aux images
    # Pas encore de description visuelle : elles seront ajoutées
    # après analyse des images par un modèle vision.
    for index, image in enumerate(page.get("images", [])):

        image_path = Path(image["image_path"])

        chunks.append(
            create_chunk(
                document_name,
                source_path,
                page_number,
                "image",
                index,
                "",
                metadata={
                    "image_path": image["image_path"],
                    "image_exists": (
                        BASE_DIR / image_path
                    ).is_file(),
                    "image_index": image.get(
                        "image_index", index + 1
                    ),
                },
            )
        )

    return chunks


def main():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    all_chunks = []

    json_files = sorted(DATA_DIR.glob("*.json"))

    print(f"Fichiers JSON trouvés : {len(json_files)}")

    for file_path in json_files:

        try:
            pages = json.loads(
                file_path.read_text(encoding="utf-8")
            )

            for page in pages:
                all_chunks.extend(process_page(page))

            print(
                f"[OK] {file_path.name} "
                f"| {len(pages)} pages"
            )

        except Exception as error:
            print(f"[ERREUR] {file_path.name} : {error}")

    output_file = OUTPUT_DIR / "chunks.json"

    output_file.write_text(
        json.dumps(
            all_chunks,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    # Bilan par type
    counts = {
        content_type: sum(
            chunk["content_type"] == content_type
            for chunk in all_chunks
        )
        for content_type in ("text", "table", "image")
    }

    print("\n========== BILAN DU CHUNKING ==========")
    print("Total chunks :", len(all_chunks))
    print("Chunks texte :", counts["text"])
    print("Chunks tableaux :", counts["table"])
    print("Références images :", counts["image"])
    print("Fichier :", output_file)


if __name__ == "__main__":
    main()
