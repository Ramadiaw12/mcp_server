
import json
import base64
import urllib.request
import time
import io

from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).resolve().parents[1]

MANIFEST = BASE_DIR / "documents/processed/image_manifest.json"
OLLAMA_URL = "http://localhost:11435/api/chat"
MODEL = "qwen3.5:4b"


def prepare_image(image_path: Path) -> str:
    with Image.open(image_path) as image:
        image = image.convert("RGB")
        image.thumbnail((1280, 1280))

        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=85)

    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def describe_image(image_path: Path) -> str:
    image_base64 = prepare_image(image_path)

    payload = {
        "model": MODEL,
        "stream": False,
        "messages": [
            {
                "role": "user",
                "content": (
                    "Tu analyses une illustration issue d'un manuel "
                    "technique de maintenance. Décris uniquement les "
                    "éléments visibles : composants, opérations, "
                    "mouvements, flèches, symboles et étapes. "
                    "Ne devine rien. Réponds en français avec "
                    "une description technique concise."
                ),
                "images": [image_base64]
            }
        ],
        "options": {
            "temperature": 0.1
        }
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    start = time.time()

    with urllib.request.urlopen(request, timeout=600) as response:
        result = json.loads(response.read().decode("utf-8"))

    print(f"Temps d'analyse : {time.time() - start:.1f} secondes")

    return result["message"]["content"]


def main():
    with MANIFEST.open("r", encoding="utf-8") as file:
        manifest = json.load(file)

    image = manifest[0]
    image_path = BASE_DIR / image["image_path"]

    print("Modèle :", MODEL)
    print("Image :", image["filename"])
    print("Dimensions originales :", image["width"], "x", image["height"])
    print("Manuel :", image["document_name"])
    print("Page :", image["page_number"])
    print("\nAnalyse en cours...")

    description = describe_image(image_path)

    print("\n===== DESCRIPTION DE QWEN =====")
    print(description)


if __name__ == "__main__":
    main()
