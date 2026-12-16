
from pathlib import Path
import csv
import json

BASE_DIR = Path(__file__).resolve().parents[1]

CSV_FILE = BASE_DIR / "documents/processed/images_review.csv"
DATA_DIR = BASE_DIR / "documents/extracted/data"
OUTPUT_DIR = BASE_DIR / "documents/processed"

JSON_OUTPUT = OUTPUT_DIR / "image_manifest.json"
CSV_OUTPUT = OUTPUT_DIR / "image_manifest.csv"


def build_manifest():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Charger les images candidates
    candidates = {}

    with CSV_FILE.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row.get("category") != "candidate":
                continue

            candidates[row["path"]] = row

    print(f"Images candidates : {len(candidates)}")

    # 2. Parcourir les JSON des manuels
    manifest = []

    for json_file in sorted(DATA_DIR.glob("*.json")):
        pages = json.loads(json_file.read_text(encoding="utf-8"))

        for page in pages:
            for image in page.get("images", []):
                image_path = image.get("image_path")

                if image_path not in candidates:
                    continue

                candidate = candidates[image_path]

                manifest.append({
                    "filename": candidate["filename"],
                    "image_path": image_path,
                    "document_name": page["document_name"],
                    "source_path": page["source_path"],
                    "page_number": page["page_number"],
                    "image_index": image.get("image_index"),
                    "xref": image.get("xref"),
                    "width": int(candidate["width"]),
                    "height": int(candidate["height"]),
                    "size_bytes": int(candidate["size_bytes"]),
                    "format": candidate["format"],
                    "sha256": candidate["sha256"],
                    "status": "selected",
                    "description": None
                })

    # 3. Vérifier les images sans référence documentaire
    matched_paths = {item["image_path"] for item in manifest}
    unmatched = set(candidates) - matched_paths

    # 4. Enregistrer le manifeste JSON
    JSON_OUTPUT.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    # 5. Enregistrer également une version CSV
    if manifest:
        with CSV_OUTPUT.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=manifest[0].keys()
            )
            writer.writeheader()
            writer.writerows(manifest)

    print("\n===== RÉSULTAT =====")
    print(f"Images candidates : {len(candidates)}")
    print(f"Images reliées à un manuel : {len(matched_paths)}")
    print(f"Références image/page : {len(manifest)}")
    print(f"Images sans référence : {len(unmatched)}")

    if unmatched:
        print("\nExemples sans référence :")
        for path in sorted(unmatched)[:10]:
            print("-", path)

    print("\nFichiers créés :")
    print(JSON_OUTPUT)
    print(CSV_OUTPUT)


if __name__ == "__main__":
    build_manifest()


