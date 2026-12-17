# Avec ce script, on génère les embeddings pour les chunks de texte enrichis à l'aide du modèle embeddinggemma-2.
import json
import os
import time
import urllib.request
from pathlib import Path

# Répertoire de base du projet
MODEL = "embeddinggemma-2:latest"
OLLAMA_URL = os.getenv("OLLAMA_HOST", "http://localhost:11435").rstrip("/")
INPUT_FILE = Path("documents/processed/chunks_enriched.json")
OUTPUT_FILE = Path("documents/processed/embeddings.jsonl")
BATCH_SIZE = 32
EXPECTED_DIMENSIONS = 768

# Ici , on vérifie si le fichier d'entrée existe et on quitte le script si ce n'est pas le cas
with INPUT_FILE.open(encoding="utf-8") as f:
    chunks = json.load(f)

# Ne garder que les chunks contenant du texte
chunks = [c for c in chunks if c.get("content", "").strip()]

# Reprendre les chunks déjà calculés
completed = set()
if OUTPUT_FILE.exists():
    with OUTPUT_FILE.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                completed.add(json.loads(line)["chunk_id"])
# On calcule les chunks restants à vectoriser et on affiche le nombre de chunks à traiter, déjà calculés et restants
remaining = [c for c in chunks if c["chunk_id"] not in completed]
# on affiche les 
print(f"Chunks à vectoriser : {len(chunks)}")
print(f"Déjà calculés : {len(completed)}")
print(f"Restants : {len(remaining)}")

if not remaining:
    print("Tous les embeddings sont déjà disponibles.")
    raise SystemExit(0)

url = f"{OLLAMA_URL}/api/embed"

# ALors là, 
with OUTPUT_FILE.open("a", encoding="utf-8") as output:
    for start in range(0, len(remaining), BATCH_SIZE):
        batch = remaining[start:start + BATCH_SIZE]

        payload = json.dumps({
            "model": MODEL,
            "input": [c["content"] for c in batch]
        }).encode("utf-8")

        request = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        try:
            with urllib.request.urlopen(request, timeout=300) as response:
                result = json.loads(response.read())

            vectors = result["embeddings"]

            if len(vectors) != len(batch):
                raise ValueError("Nombre d'embeddings incorrect.")

            for chunk, vector in zip(batch, vectors):
                if len(vector) != EXPECTED_DIMENSIONS:
                    raise ValueError(
                        f"Dimension incorrecte : {len(vector)}"
                    )

                record = dict(chunk)
                record["embedding"] = vector
                output.write(json.dumps(record, ensure_ascii=False) + "\n")

            output.flush()

            done = min(start + BATCH_SIZE, len(remaining))
            print(
                f"Progression : {done}/{len(remaining)} "
                f"— total enregistré : {len(completed) + done}"
            )

        except Exception as e:
            print(f"\nErreur au lot commençant à {start} : {e}")
            print("Relance le script pour reprendre.")
            raise

print("\nGénération terminée.")
print("Fichier :", OUTPUT_FILE)
print("Embeddings générés :", len(chunks))
print("Dimension :", EXPECTED_DIMENSIONS)
