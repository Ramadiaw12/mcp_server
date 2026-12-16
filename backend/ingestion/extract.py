# Dans ce file, nous définissons une fonction extract_pdf qui prend en entrée le chemin d'un fichier PDF et retourne une liste de dictionnaires contenant le numéro de page, le texte extrait, les tableaux et les images intégrées de chaque page. La fonction utilise la bibliothèque PyMuPDF (pymupdf) pour ouvrir le PDF et extraire les informations de chaque page. Les images sont extraites et sauvegardées dans un répertoire spécifique, tandis que les tableaux sont extraits en conservant leur structure. Les résultats sont ensuite sauvegardés dans un fichier JSON pour chaque manuel traité.
from pathlib import Path
import json
import pymupdf


BASE_DIR = Path(__file__).resolve().parents[1]

MANUALS_DIR = BASE_DIR / "documents" / "manuals"
OUTPUT_DIR = BASE_DIR / "documents" / "extracted"

IMAGES_DIR = OUTPUT_DIR / "images"
DATA_DIR = OUTPUT_DIR / "data"

# on extrait les images intégrées dans une page PDF et les sauvegarde dans un répertoire spécifique. La fonction prend en entrée la page, le nom du document et le numéro de page. Elle parcourt toutes les images intégrées dans la page, extrait les données de l'image, crée un nom de fichier unique pour chaque image et sauvegarde l'image dans le répertoire IMAGES_DIR. Les informations sur chaque image extraite sont ensuite ajoutées à une liste qui est renvoyée à la fin de la fonction.
def extract_images(page, document_name, page_number):
    """Extrait les images intégrées dans une page."""

    images = []
    # on parcourt toutes les images intégrées dans la page PDF en utilisant la méthode get_images() de PyMuPDF. Pour chaque image, nous extrayons les données de l'image à partir de la référence xref et créons un nom de fichier unique pour chaque image en utilisant le nom du document, le numéro de page et l'index de l'image. Ensuite, nous sauvegardons l'image dans le répertoire IMAGES_DIR et ajoutons les informations sur l'image extraite à la liste images.
    for image_index, image_info in enumerate(
        page.get_images(full=True), start=1
    ):
        xref = image_info[0]

        try: # on extrait les données de l'image à partir de la référence xref et crée un nom de fichier unique pour chaque image en utilisant le nom du document, le numéro de page et l'index de l'image. Ensuite, nous sauvegardons l'image dans le répertoire IMAGES_DIR et ajoutons les informations sur l'image extraite à la liste images.
            image_data = page.parent.extract_image(xref) 

            extension = image_data["ext"]

            filename = (
                f"{Path(document_name).stem}"
                f"_page_{page_number}"
                f"_image_{image_index}.{extension}"
            )

            image_path = IMAGES_DIR / filename

            image_path.write_bytes(image_data["image"])

            images.append({
                "image_index": image_index,
                "image_path": str(image_path.relative_to(BASE_DIR)),
                "extension": extension,
                "xref": xref,
            })

        except Exception as error:
            print(
                f"[IMAGE] Erreur page {page_number}, "
                f"image {image_index} : {error}"
            )

    return images

# ici, nous définissons la fonction extract_tables qui prend en entrée une page PDF et retourne une liste de dictionnaires contenant les tableaux extraits de cette page. La fonction utilise la méthode find_tables() de PyMuPDF pour détecter les tableaux présents dans la page. Pour chaque tableau trouvé, elle extrait les lignes et les colonnes tout en conservant leur structure. Les informations sur chaque tableau extrait sont ensuite ajoutées à une liste qui est renvoyée à la fin de la fonction.
def extract_tables(page):
    """Extrait les tableaux en conservant leur structure."""

    extracted_tables = []

    try:
        found_tables = page.find_tables()

        for table_index, table in enumerate(
            found_tables.tables, start=1
        ):
            rows = table.extract()

            extracted_tables.append({
                "table_index": table_index,
                "rows": rows,
            })

    except Exception as error:
        print(f"[TABLEAU] Erreur d'extraction : {error}")

    return extracted_tables

# alors là, nous définissons la fonction extract_pdf qui prend en entrée le chemin d'un fichier PDF et retourne une liste de dictionnaires contenant le numéro de page, le texte extrait, les tableaux et les images intégrées de chaque page. La fonction utilise la bibliothèque PyMuPDF (pymupdf) pour ouvrir le PDF et extraire les informations de chaque page. Les images sont extraites et sauvegardées dans un répertoire spécifique, tandis que les tableaux sont extraits en conservant leur structure. Les résultats sont ensuite sauvegardés dans un fichier JSON pour chaque manuel traité.
def extract_pdf(pdf_path):
    """Extrait texte, tableaux et images d'un manuel."""

    extracted_pages = []

    with pymupdf.open(pdf_path) as pdf:

        for page_number, page in enumerate(pdf, start=1):

            text = page.get_text("text").strip()

            tables = extract_tables(page)

            images = extract_images(
                page,
                pdf_path.name,
                page_number,
            )

            extracted_pages.append({
                "document_name": pdf_path.name,
                "source_path": str(pdf_path),
                "page_number": page_number,
                "content": text,
                "tables": tables,
                "images": images,
            })

    return extracted_pages


def main():

    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted(MANUALS_DIR.glob("*.pdf"))

    print(f"Manuels à traiter : {len(pdf_files)}")

    total_pages = 0
    total_images = 0
    total_tables = 0

    for pdf_path in pdf_files:

        try:
            pages = extract_pdf(pdf_path)

            output_file = (
                DATA_DIR / f"{pdf_path.stem}.json"
            )

            with output_file.open(
                "w", encoding="utf-8"
            ) as file:
                json.dump(
                    pages,
                    file,
                    ensure_ascii=False,
                    indent=2,
                )

            page_images = sum(
                len(page["images"]) for page in pages
            )

            page_tables = sum(
                len(page["tables"]) for page in pages
            )

            total_pages += len(pages)
            total_images += page_images
            total_tables += page_tables

            print(
                f"[OK] {pdf_path.name} | "
                f"{len(pages)} pages | "
                f"{page_tables} tableaux | "
                f"{page_images} images"
            )

        except Exception as error:
            print(f"[ERREUR] {pdf_path.name} : {error}")

    print("\n========== BILAN ==========")
    print(f"Pages traitées : {total_pages}")
    print(f"Tableaux extraits : {total_tables}")
    print(f"Images extraites : {total_images}")
    print(f"Données JSON : {DATA_DIR}")


if __name__ == "__main__":
    main()
