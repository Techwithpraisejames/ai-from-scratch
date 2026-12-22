"""Download the optional VoxNexus model from its official Hugging Face repo."""
import hashlib
from pathlib import Path

from voice import MODEL_ID, MODEL_ROOT, MODEL_DIR, MODEL_FILES


def verify_model(model_dir):
    """Check required files against the publisher's SHA-256 manifest."""
    model_dir = Path(model_dir)
    manifest = {}
    for line in (model_dir / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        parts = line.split(maxsplit=1)
        if len(parts) == 2:
            digest, filename = parts
            manifest[Path(filename.lstrip("*")).name] = digest.lower()
    for name in MODEL_FILES:
        path = model_dir / name
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if manifest.get(name) != actual:
            raise RuntimeError(f"Checksum verification failed for {name}. Download the model again.")


def main():
    from huggingface_hub import snapshot_download

    snapshot_download(
        repo_id=MODEL_ID,
        local_dir=str(MODEL_ROOT),
        allow_patterns=[f"offline-int8/{name}" for name in (*MODEL_FILES, "SHA256SUMS")]
        + ["LICENSE", "NOTICE"],
    )
    verify_model(MODEL_DIR)
    print(f"VoxNexus model ready: {MODEL_DIR}")


if __name__ == "__main__":
    main()
