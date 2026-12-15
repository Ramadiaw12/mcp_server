
# Avec ce fichier, nous définissons une fonction extract_pdf_pages qui prend en entrée le chemin d'un fichier PDF et retourne une liste de dictionnaires contenant le numéro de page et le texte extrait de chaque page.
from pathlib import Path
import fitz

# Là, nous définissons la fonction extract_pdf_pages qui utilise la bibliothèque PyMuPDF (fitz) pour ouvrir le fichier PDF et extraire le texte de chaque page. La fonction vérifie d'abord si le fichier existe et s'il s'agit bien d'un PDF. Ensuite, elle parcourt chaque page du PDF, extrait le texte et l'ajoute à une liste de dictionnaires avec le numéro de page correspondant.
def extract_pdf_pages(pdf_path: str) -> list[dict]:
    """
    Extrait le texte de chaque page d'un PDF.
    Les numéros de pages commencent à 1.
    """
    path = Path(pdf_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF introuvable : {path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Le fichier fourni n'est pas un PDF.")

    pages = []
    # Utilisation de fitz pour ouvrir le PDF et extraire le texte de chaque page
    with fitz.open(path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()

            if text:
                pages.append({
                    "page_number": page_number,
                    "content": text,
                })

    return pages
