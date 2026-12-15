# Alors là, nous définissons la fonction extract_pdf_pages qui utilise la bibliothèque PyMuPDF (fitz) pour ouvrir le fichier PDF et extraire le texte de chaque page. La fonction vérifie d'abord si le fichier existe et s'il s'agit bien d'un PDF. Ensuite, elle parcourt chaque page du PDF, extrait le texte et l'ajoute à une liste de dictionnaires avec le numéro de page correspondant.  

from pathlib import Path
import pymupdf


MANUALS_DIR = Path(__file__).resolve().parents[1] / "documents" / "manuals"

# la fonction extract_pdf_pages est utilisée pour extraire le texte de chaque page d'un fichier PDF. Elle prend en entrée le chemin du fichier PDF et retourne une liste de dictionnaires contenant le numéro de page et le texte extrait de chaque page. Les numéros de pages commencent à 1.
def extract_pdf(pdf_path: Path) -> list[dict]:
    """
    Extrait le texte de chaque page d'un PDF.
    Conserve le numéro de page pour les futures citations.
    """
    pages = []

    with pymupdf.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()

            if not text:
                continue

            pages.append({
                "document_name": pdf_path.name,
                "source_path": str(pdf_path),
                "page_number": page_number,
                "content": text,
            })

    return pages

# la fonction extract_all_manuals est utilisée pour extraire le texte de tous les fichiers PDF présents dans le répertoire MANUALS_DIR. Elle parcourt chaque fichier PDF, appelle la fonction extract_pdf pour extraire le texte de chaque page, et ajoute les résultats à une liste globale all_pages. Elle affiche également des messages indiquant le nombre de pages extraites pour chaque manuel et le total de pages extraites.
def extract_all_manuals() -> list[dict]:
    """Extrait le texte de tous les manuels PDF."""

    all_pages = []

    pdf_files = sorted(MANUALS_DIR.glob("*.pdf"))

    print(f"Manuels trouvés : {len(pdf_files)}")

    # ici, nous parcourons chaque fichier PDF trouvé dans le répertoire MANUALS_DIR. 
    # Pour chaque fichier, nous appelons la fonction extract_pdf pour extraire le texte de chaque page. Si l'extraction réussit, nous ajoutons les pages extraites à la liste all_pages et affichons un message indiquant le nombre de pages extraites pour ce manuel. Si une erreur se produit lors de l'extraction, nous affichons un message d'erreur avec le nom du fichier et l'erreur rencontrée.
    for pdf_path in pdf_files:
        try:
            pages = extract_pdf(pdf_path)
            all_pages.extend(pages)

            print(
                f"[OK] {pdf_path.name} "
                f"| {len(pages)} pages avec du texte"
            )

        except Exception as error:
            print(f"[ERREUR] {pdf_path.name} : {error}")

    print(f"\nTotal de pages extraites : {len(all_pages)}")

    return all_pages


if __name__ == "__main__":
    extract_all_manuals()
