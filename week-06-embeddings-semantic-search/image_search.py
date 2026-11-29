"""Optional text-to-image retrieval with local photos."""
import argparse
from pathlib import Path
import numpy as np
import torch
from PIL import Image
from semantic_search import unit_vectors, cosine_scores
from sentence_transformers import SentenceTransformer

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("query")
    args = parser.parse_args()
    paths = sorted(p for p in args.folder.iterdir() if p.is_file() and p.suffix.lower() in {".jpg",".jpeg",".png",".webp"})
    if not paths:
        raise SystemExit("Provide a folder containing photos.")
    print(f"Found {len(paths)} images", flush=True)
    model = SentenceTransformer("google/embeddinggemma-2", model_kwargs={"dtype": torch.float32})
    vectors = []
    for index, path in enumerate(paths, 1):
        print(f"Encoding image {index}/{len(paths)}: {path.name}", flush=True)
        with Image.open(path) as source:
            photo = source.convert("RGB")
            vectors.append(model.encode([{"image": photo}], normalize_embeddings=False, batch_size=1, show_progress_bar=False)[0])
    images = unit_vectors(vectors)
    print("Image matrix shape:", images.shape, flush=True)
    print("Encoding query:", args.query, flush=True)
    query = unit_vectors(model.encode_query([args.query], normalize_embeddings=False))
    scores = cosine_scores(images, query[0])
    print("Top matches:", flush=True)
    for i in np.argsort(-scores)[:3]:
        print(f"{scores[i]:.6f} {paths[i]}")

if __name__ == "__main__":
    main()
