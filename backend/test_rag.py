
from retrieval.retriever import DocumentRetriever
from retrieval.answer_generator import AnswerGenerator


def main():
    question = (
        "Comment résoudre un problème de bourrage papier "
        "dans une imprimante ?"
    )

    retriever = DocumentRetriever()
    generator = AnswerGenerator()

    print("\n1. Recherche du meilleur manuel...")

    initial_results = retriever.search(question, top_k=5)

    if not initial_results:
        print("Aucun passage pertinent trouvé.")
        return

    best_manual = initial_results[0]["document_name"]

    print(f"Manuel sélectionné : {best_manual}")

    print("\n2. Recherche dans ce manuel uniquement...")

    chunks = retriever.search(
        question,
        top_k=5,
        document_name=best_manual,
        content_types=["text", "table"],
    )

    print(f"Passages récupérés : {len(chunks)}")

    print("\n3. Génération de la réponse SAVIA...")

    answer = generator.generate(question, chunks)

    print("\n" + "=" * 70)
    print("RÉPONSE DE SAVIA")
    print("=" * 70)
    print(answer)

    print("\n" + "=" * 70)
    print("SOURCES DOCUMENTAIRES")
    print("=" * 70)

    for chunk in chunks:
        print(
            f"- {chunk['document_name']} "
            f"| Page {chunk['page_number']}"
        )


if __name__ == "__main__":
    main()
