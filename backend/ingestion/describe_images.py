# ce file est utilisé pour décrire les images candidates extraites des documents PDF à l'aide du modèle Qwen Vision.
from pathlib import Path
import argparse
import base64
import json
import os
import tempfile
import urllib.request
import urllib.error
from PIL import Image
from io import BytesIO

BASE_DIR = Path(__file__).resolve().parents[1]
MANIFEST = BASE_DIR / "documents/processed/image_manifest.json"

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11435")
MODEL = "qwen3.5:4b"

PROMPT = """
Analyse cette image issue d'un manuel technique de maintenance.

Rédige une description en français, concise et utile pour un technicien SAV.
Décris uniquement les éléments réellement visibles :
- type de machine ou de composant identifiable ;
- pièces, boutons, connecteurs ou éléments visibles ;
- positions, numéros et relations spatiales utiles ;
- éventuels textes ou repères lisibles.

Ne devine pas la fonction d'une pièce si elle n'est pas identifiable.
Ne donne aucune procédure de réparation non visible dans l'image.
Si un élément est incertain, indique-le explicitement.

Retourne uniquement la description, en 50 à 100 mots.
"""

def save_manifest(data):
    """Sauvegarde atomique du manifeste."""
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.NamedTemporaryFile(
        "w",
        encoding="utf-8",
        dir=MANIFEST.parent,
        delete=False,
    ) as tmp:
        json.dump(data, tmp, ensure_ascii=False, indent=2)
        temp_path = Path(tmp.name)

    temp_path.replace(MANIFEST)


def describe_image(image_path):
    """Envoie une image à Qwen Vision et récupère sa description."""

    with Image.open(image_path) as img:
        img = img.convert("RGB")
        img.thumbnail((768, 768))

        buffer = BytesIO()
        img.save(buffer, format="JPEG", quality=80)

    image_base64 = base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")

    payload = {
        "model": MODEL,
        "stream": False,
        "messages": [
            {
                "role": "user",
                "content": PROMPT,
                "images": [image_base64],
            }
        ],
        "options": {
            "num_ctx": 4096,
        },
    }

    request = urllib.request.Request(
        f"{OLLAMA_HOST}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=600) as response:
        result = json.loads(response.read().decode("utf-8"))

    return result["message"]["content"].strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=3)
    args = parser.parse_args()

    if not MANIFEST.exists():
        raise FileNotFoundError(MANIFEST)

    data = json.loads(MANIFEST.read_text(encoding="utf-8"))

    # Sauvegarde initiale pour conserver une copie du manifeste original.
    backup = MANIFEST.with_suffix(".json.bak")
    if not backup.exists():
        backup.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    pending = [
        item for item in data
        if item.get("status") == "selected"
        and not item.get("description")
    ]

    selected = pending[:args.limit]

    print(f"Images à traiter : {len(selected)}")
    print(f"Images restantes après ce lot : {len(pending) - len(selected)}")

    for position, item in enumerate(selected, start=1):
        image_path = BASE_DIR / item["image_path"]

        print(
            f"\n[{position}/{len(selected)}] "
            f"{item['filename']}",
            flush=True,
        )

        if not image_path.is_file():
            print(f"[ERREUR] Image introuvable : {image_path}")
            continue

        try:
            description = describe_image(image_path)

            if not description:
                raise ValueError("Description vide retournée par le modèle.")

            item["description"] = description
            item["description_model"] = MODEL
            item["description_status"] = "completed"

            # Sauvegarde après chaque image : reprise possible.
            save_manifest(data)

            print(f"[OK] {description}", flush=True)

        except Exception as error:
            print(f"[ERREUR] {error}", flush=True)
            print("Arrêt du lot. Les résultats précédents sont sauvegardés.")
            break

    completed = sum(
        bool(item.get("description"))
        for item in data
    )

    print("\n========== BILAN ==========")
    print(f"Descriptions disponibles : {completed}/{len(data)}")
    print(f"Images restantes : {len(data) - completed}")


if __name__ == "__main__":
    main()
