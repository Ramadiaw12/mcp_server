# ce fichier est utilisé pour créer des planches contact à partir des images candidates extraites des documents PDF.
from pathlib import Path
import csv
import math

from PIL import Image, ImageDraw, ImageFont

# on définit les chemins de base pour les fichiers de données et de sortie
BASE_DIR = Path(__file__).resolve().parents[1]
CSV_FILE = BASE_DIR / "documents/processed/images_review.csv"
OUTPUT_DIR = BASE_DIR / "documents/processed/contact_sheets"

# on definit les paramètres pour la création des planches contact
BATCH_SIZE = 100
THUMB_WIDTH = 180
THUMB_HEIGHT = 140
CELL_WIDTH = 210
CELL_HEIGHT = 185
COLUMNS = 5

# on définit une fonction pour créer les planches contact à partir des images candidates
def create_contact_sheets():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    candidates = []

    #ici, on lit le fichier CSV pour récupérer les images candidates
    with CSV_FILE.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        # on parcours chaque ligne du fichier CSV pour récupérer les images candidates 
        for row in reader:
            if not row or row.get("category") != "candidate":
                continue

            if not row.get("filename") or not row.get("path"):
                continue

            candidates.append(row)

    print(f"Images candidates trouvées : {len(candidates)}")

    # on définit la police par défaut pour le texte sur les planches contact
    font = ImageFont.load_default()
    total_batches = math.ceil(len(candidates) / BATCH_SIZE)

    # on crée les planches contact par lots d'images candidates
    for batch_index in range(total_batches):
        batch = candidates[
            batch_index * BATCH_SIZE:
            (batch_index + 1) * BATCH_SIZE
        ]

        rows = math.ceil(len(batch) / COLUMNS)

        sheet = Image.new(
            "RGB",
            (COLUMNS * CELL_WIDTH, rows * CELL_HEIGHT),
            "white"
        )

        draw = ImageDraw.Draw(sheet)

        # on parcours chaque image du lot pour les ajouter à la planche contact
        for index, item in enumerate(batch):
            filename = item["filename"]
            image_path = BASE_DIR / item["path"]

            x = (index % COLUMNS) * CELL_WIDTH
            y = (index // COLUMNS) * CELL_HEIGHT

            # on ouvre l'image, on la redimensionne et on l'ajoute à la planche contact avec le texte associé
            try:
                with Image.open(image_path) as source:
                    image = source.convert("RGB")
                    image.thumbnail((THUMB_WIDTH, THUMB_HEIGHT))
                # on calcule les coordonnées pour centrer l'image dans la cellule de la planche contact
                image_x = x + (CELL_WIDTH - image.width) // 2
                image_y = y + 5
                sheet.paste(image, (image_x, image_y))
                # on divise le nom de fichier en plusieurs lignes si nécessaire pour l'afficher correctement sur la planche contact
                lines = [
                    filename[i:i + 30]
                    for i in range(0, len(filename), 30)
                ]

                text_y = y + THUMB_HEIGHT + 12

                # on affiche les deux premières lignes du nom de fichier sur la planche contact
                for line in lines[:2]:
                    draw.text(
                        (x + 5, text_y),
                        line,
                        fill="black",
                        font=font
                    )
                    text_y += 12
                # on affiche les dimensions de l'image sur la planche contact
                draw.text(
                    (x + 5, y + CELL_HEIGHT - 18),
                    f"{item.get('width', '?')}x{item.get('height', '?')}",
                    fill="gray",
                    font=font
                )
            # on gère les erreurs lors de l'ouverture ou du traitement des images et on les affiche sur la planche contact
            except Exception as error:
                print(f"Image ignorée : {filename} — {error}")
                draw.text(
                    (x + 5, y + 10),
                    f"Erreur : {filename[:25]}",
                    fill="red",
                    font=font
                )
        # on enregistre la planche contact dans le répertoire de sortie avec un nom de fichier basé sur l'index du lot
        output_file = OUTPUT_DIR / f"candidates_{batch_index + 1:02d}.jpg"
        sheet.save(output_file, quality=85)

        print(f"Créé : {output_file}")

    print("\nToutes les planches sont prêtes.")


if __name__ == "__main__":
    create_contact_sheets()
