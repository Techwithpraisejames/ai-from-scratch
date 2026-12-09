"""Build a local vector index from the fictional company handbook."""
from pathlib import Path
import json
import numpy as np

ROOT = Path(__file__).resolve().parent
MODEL = "google/embeddinggemma-2"
INDEX = ROOT / "index"

def load_chunks(directory, size=100, overlap=20):
    if not 0 <= overlap < size:
        raise ValueError("Require 0 <= overlap < size")
    chunks = []
    for path in sorted(Path(directory).rglob("*.md")):
        words = path.read_text(encoding="utf-8").split()
        for start in range(0, len(words), size - overlap):
            part = words[start:start + size]
            if not part:
                break
            chunks.append({"id": f"{path.relative_to(directory).as_posix()}:{start}",
                           "source": path.relative_to(directory).as_posix(),
                           "text": " ".join(part)})
            if start + size >= len(words):
                break
    return chunks

def load_model():
    import torch
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL, model_kwargs={"dtype": torch.float32})

def build_index():
    chunks = load_chunks(ROOT / "documents")
    if not chunks:
        raise ValueError("No documents found")
    model = load_model()
    vectors = np.asarray(model.encode_document([c["text"] for c in chunks],
                         normalize_embeddings=True, batch_size=4), dtype=np.float32)
    INDEX.mkdir(exist_ok=True)
    np.save(INDEX / "vectors.npy", vectors)
    (INDEX / "chunks.json").write_text(json.dumps(chunks, indent=2), encoding="utf-8")
    print(f"Indexed {len(chunks)} chunks from {len(set(c['source'] for c in chunks))} documents")

if __name__ == "__main__":
    build_index()
