# cette fichier inspecte les fichiers PDF dans le répertoire "documents/manuals" et affiche des informations sur chaque PDF, telles que le nombre de pages, le nombre d'images intégrées, le nombre de pages avec des tableaux détectés et le nombre de pages sans texte extrait.
from pathlib import Path
import pymupdf

MANUALS_DIR = Path("documents/manuals")

# alors là , nous définissons la fonction inspect_pdf qui prend en entrée le chemin d'un fichier PDF et affiche des informations sur ce PDF. La fonction ouvre le PDF à l'aide de la bibliothèque PyMuPDF (pymupdf), parcourt chaque page du PDF et compte le nombre d'images intégrées, le nombre de pages avec des tableaux détectés et le nombre de pages sans texte extrait. Les résultats sont ensuite affichés dans la console.   
def inspect_pdf(pdf_path: Path):
    print(f"\n{'=' * 65}")
    print(f"DOCUMENT : {pdf_path.name}")

    with pymupdf.open(pdf_path) as pdf:
        print(f"Nombre de pages : {len(pdf)}")

        total_images = 0
        pages_with_tables = 0
        pages_without_text = 0

        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()
            images = page.get_images(full=True)
            tables = page.find_tables()

            total_images += len(images)

            if tables.tables:
                pages_with_tables += 1

            if not text:
                pages_without_text += 1

        print(f"Images intégrées : {total_images}")
        print(f"Pages avec tableaux détectés : {pages_with_tables}")
        print(f"Pages sans texte extrait : {pages_without_text}")

# la fonction main est utilisée pour parcourir tous les fichiers PDF présents dans le répertoire MANUALS_DIR, appeler la fonction inspect_pdf pour chaque fichier et afficher les informations sur chaque PDF. Si une erreur se produit lors de l'inspection d'un PDF, un message d'erreur est affiché avec le nom du fichier et l'erreur rencontrée.
def main():
    pdf_files = sorted(MANUALS_DIR.glob("*.pdf"))

    print(f"Nombre de PDF : {len(pdf_files)}")

    # ici, nous parcourons chaque fichier PDF trouvé dans le répertoire MANUALS_DIR. Pour chaque fichier, nous appelons la fonction inspect_pdf pour afficher les informations sur ce PDF. Si une erreur se produit lors de l'inspection, nous affichons un message d'erreur avec le nom du fichier et l'erreur rencontrée.
    for pdf_path in pdf_files:
        try:
            inspect_pdf(pdf_path)
        except Exception as error:
            print(f"ERREUR : {error}")


if __name__ == "__main__":
    main()
