from retrieval.retriever import DocumentRetriever


def main():
    retriever = DocumentRetriever()

    question = "Comment résoudre un problème de bourrage papier dans une imprimante ?"

    print(f"\nQuestion : {question}")
    print("\nRecherche en cours...\n")

    results = retriever.search(question, top_k=5)

    if not results:
        print("Aucun résultat trouvé.")
        return

    for i, result in enumerate(results, start=1):
        print("=" * 70)
        print(f"Résultat {i}")
        print(f"Manuel : {result['document_name']}")
        print(f"Page : {result['page_number']}")
        print(f"Type : {result['content_type']}")
        print(f"Similarité : {result['similarity']}")
        print("\nContenu :")
        print(result["content"][:1000])
        print()


if __name__ == "__main__":
    main()