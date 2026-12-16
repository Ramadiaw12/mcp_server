
from pathlib import Path
import csv
import math

from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parents[1]
CSV_FILE = BASE_DIR / "documents/processed/images_review.csv"
OUTPUT_DIR = BASE_DIR / "documents/processed/contact_sheets"

BATCH_SIZE = 100
THUMB_WIDTH = 180
THUMB_HEIGHT = 140
CELL_WIDTH = 210
CELL_HEIGHT = 185
COLUMNS = 5


def create_contact_sheets():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    candidates = []

    with CSV_FILE.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if not row or row.get("category") != "candidate":
                continue

            if not row.get("filename") or not row.get("path"):
                continue

            candidates.append(row)

    print(f"Images candidates trouvées : {len(candidates)}")

    font = ImageFont.load_default()
    total_batches = math.ceil(len(candidates) / BATCH_SIZE)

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

        for index, item in enumerate(batch):
            filename = item["filename"]
            image_path = BASE_DIR / item["path"]

            x = (index % COLUMNS) * CELL_WIDTH
            y = (index // COLUMNS) * CELL_HEIGHT

            try:
                with Image.open(image_path) as source:
                    image = source.convert("RGB")
                    image.thumbnail((THUMB_WIDTH, THUMB_HEIGHT))

                image_x = x + (CELL_WIDTH - image.width) // 2
                image_y = y + 5
                sheet.paste(image, (image_x, image_y))

                lines = [
                    filename[i:i + 30]
                    for i in range(0, len(filename), 30)
                ]

                text_y = y + THUMB_HEIGHT + 12

                for line in lines[:2]:
                    draw.text(
                        (x + 5, text_y),
                        line,
                        fill="black",
                        font=font
                    )
                    text_y += 12

                draw.text(
                    (x + 5, y + CELL_HEIGHT - 18),
                    f"{item.get('width', '?')}x{item.get('height', '?')}",
                    fill="gray",
                    font=font
                )

            except Exception as error:
                print(f"Image ignorée : {filename} — {error}")
                draw.text(
                    (x + 5, y + 10),
                    f"Erreur : {filename[:25]}",
                    fill="red",
                    font=font
                )

        output_file = OUTPUT_DIR / f"candidates_{batch_index + 1:02d}.jpg"
        sheet.save(output_file, quality=85)

        print(f"Créé : {output_file}")

    print("\nToutes les planches sont prêtes.")


if __name__ == "__main__":
    create_contact_sheets()
