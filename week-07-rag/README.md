# RAG from scratch with Python

**AI From Scratch — Week 7**

Development version. The video and recorded experiment results will be added after live testing.

Build a document assistant over 50 fictional company policies across six departments. Reuse Week 6's local EmbeddingGemma 2 model and cosine similarity; use the OpenAI API for answer generation. No LangChain or external vector database.

## Setup

From this folder, activate your Week 6 environment or create a Python virtual environment, then run:

```bash
python -m pip install -r requirements.txt
python ingest.py
python -m pytest -q
```

Copy .env.example to .env and supply your own OpenAI API key and the default generation model, `gpt-6.2-sol` (or another available Responses API model). The first embedding run requires model download and any applicable Hugging Face access. Generation sends retrieved passages to OpenAI and may incur API charges. All bundled documents are fictional.

```bash
python rag.py "Can I carry unused annual leave into next year?"
streamlit run app.py
```

Re-run ingestion after editing documents and restart Streamlit to reload the index. Each question is independent; the chat history is displayed but not passed to the model.

## Files

- ingest.py: document loading, word-based overlapping chunks, normalized embeddings and local index.
- rag.py: top-k cosine retrieval, prompt construction and generation.
- app.py: Streamlit chat and retrieved passage inspection.
- tests/: offline checks using synthetic embeddings.
- exercises.md: manual retrieval and answer evaluation.

Previous lesson: [Embeddings and Semantic Search](../week-06-embeddings-semantic-search/README.md).
