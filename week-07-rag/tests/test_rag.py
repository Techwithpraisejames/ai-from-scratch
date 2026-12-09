import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from ingest import load_chunks, ROOT
from rag import retrieve, build_prompt

def test_corpus():
    chunks = load_chunks(ROOT / "documents")
    assert len({c["source"] for c in chunks}) == 50
    assert len({c["id"] for c in chunks}) == len(chunks)

def test_chunk_overlap(tmp_path):
    (tmp_path / "a.md").write_text(" ".join(str(i) for i in range(12)))
    chunks = load_chunks(tmp_path, size=5, overlap=2)
    assert chunks[0]["text"] == "0 1 2 3 4"
    assert chunks[1]["text"] == "3 4 5 6 7"
    assert chunks[-1]["text"].endswith("11")

def test_retrieval():
    class Model:
        def encode_query(self, *args, **kwargs):
            return [[1, 0]]
    chunks = [{"source": "a.md", "text": "A"}, {"source": "b.md", "text": "B"}]
    hits = retrieve("question", Model(), chunks, np.array([[0, 1], [1, 0]]), k=1)
    assert hits[0]["source"] == "b.md"
    assert "[1] b.md" in build_prompt("question", hits)
