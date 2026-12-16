
# Ce script est utilisé pour filtrer et classer les images extraites des documents PDF.
from pathlib import Path
from PIL import Image
import hashlib
import json
import csv

# on définit les chemins de base pour les fichiers de données et de sortie
BASE_DIR = Path(__file__).resolve().parents[1]

IMAGES_DIR = BASE_DIR / "documents/extracted/images"
OUTPUT_DIR = BASE_DIR / "documents/processed"

JSON_OUTPUT = OUTPUT_DIR / "images_review.json"
CSV_OUTPUT = OUTPUT_DIR / "images_review.csv"

# on définit une fonction pour calculer le hash SHA256 d'une image
def calculate_hash(image_path):
    """Identifie les images strictement identiques."""

    sha256 = hashlib.sha256()

    with image_path.open("rb") as file:
        for block in iter(lambda: file.read(65536), b""):
            sha256.update(block)

    return sha256.hexdigest()

# on définit une fonction pour classer les images selon leurs caractéristiques
def classify_image(width, height, size_bytes):
    """Classe les images selon leurs caractéristiques."""

    pixels = width * height
    max_dimension = max(width, height)

    # Images potentiellement trop petites pour être utiles
    if (
        max_dimension < 120
        or (pixels < 12000 and size_bytes < 5000)
    ):
        return "low_priority"

    # Images suffisamment grandes pour être étudiées
    if width >= 300 and height >= 200:
        return "candidate"

    if pixels >= 100000:
        return "candidate"

    return "manual_review"


def inspect_images():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    image_files = sorted(
        path for path in IMAGES_DIR.rglob("*")
        if path.is_file()
    )

    results = []
    seen_hashes = {}

    print(f"Images trouvées : {len(image_files)}")

    for image_path in image_files:

        try:
            size_bytes = image_path.stat().st_size
            image_hash = calculate_hash(image_path)

            with Image.open(image_path) as image:
                width, height = image.size
                image_format = image.format

            category = classify_image(
                width,
                height,
                size_bytes,
            )

            duplicate_of = seen_hashes.get(image_hash)

            if duplicate_of:
                category = "duplicate"
            else:
                seen_hashes[image_hash] = image_path.name

            results.append({
                "filename": image_path.name,
                "path": str(image_path.relative_to(BASE_DIR)),
                "width": width,
                "height": height,
                "pixels": width * height,
                "size_bytes": size_bytes,
                "format": image_format,
                "sha256": image_hash,
                "category": category,
                "duplicate_of": duplicate_of,
            })

        except Exception as error:
            print(f"[ERREUR] {image_path.name}: {error}")

    # Export JSON
    JSON_OUTPUT.write_text(
        json.dumps(results, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Export CSV
    if results:
        with CSV_OUTPUT.open(
            "w", newline="", encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=results[0].keys(),
            )

            writer.writeheader()
            writer.writerows(results)

    # Bilan
    categories = {}

    for result in results:
        category = result["category"]
        categories[category] = categories.get(category, 0) + 1

    print("\n========== CLASSIFICATION ==========")

    for category, count in categories.items():
        print(f"{category}: {count}")

    print("\nTotal analysé :", len(results))
    print("JSON :", JSON_OUTPUT)
    print("CSV :", CSV_OUTPUT)


if __name__ == "__main__":
    inspect_images()
