# Embeddings and Semantic Search with Python

**AI From Scratch | Week 6**

**[Watch the lesson](https://youtu.be/oI4llQrDuqk)**

How can a search engine find a document when your query uses completely different words? How can you find a photograph by describing what is inside it?

In this lesson, you'll build both search systems using Google's EmbeddingGemma 2. The model runs locally after the initial download, without a paid inference API or vector database.

## What you'll learn

- How embedding models represent text and images as numerical vectors.
- How vector normalization and cosine similarity help rank search results.
- How keyword search differs from semantic search.
- How to evaluate retrieval using Hit@1 and Hit@3.
- How multimodal embeddings enable text-to-image retrieval.

## Architecture

```mermaid
flowchart TD
A[24 support documents] --> B[Document embeddings]
    Q[Text query] --> C[Query embedding]
    B --> D[Normalize and compare cosine similarity]
    C --> D
    D --> E[Ranked semantic results]
    A --> F[Unique word overlap]
    Q --> F
    F --> G[Ranked keyword results]
    E --> H[Hit at 1 and Hit at 3]
    G --> H
```

For the image experiment, photographs and text queries are encoded into compatible vectors and ranked by cosine similarity.

```mermaid
flowchart TD
A[Local photos] --> B[RGB conversion and image embeddings]
    Q[Text description] --> C[Query embedding]
    B --> D[Normalize and score]
    C --> D
    D --> E[Top three photographs]
```

## Project files

| File | Purpose |
| --- | --- |
| [dataset.json](dataset.json) | 24 customer support documents and 15 search queries |
| [semantic_search.py](semantic_search.py) | Sentence similarity, keyword search, semantic search, and retrieval evaluation |
| [image_search.py](image_search.py) | Search local photographs using text queries |
| [requirements.txt](requirements.txt) | Python dependencies |

## Setup

Python 3.11+ is recommended. From the repository root:

```bash
cd week-06-embeddings-semantic-search
```

If you already have a working EmbeddingGemma 2 virtual environment, activate it and reuse it. Otherwise, create one.

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The first run downloads [EmbeddingGemma 2](https://huggingface.co/google/embeddinggemma-2) from Hugging Face. Follow the model's access and authentication instructions if prompted. Both experiments use FP32 inference, which worked on the CPU in the recorded runs.

## Experiment 1: Text embeddings and semantic search

```bash
python semantic_search.py --plot
```

The script encodes all 24 documents, compares three sentences, and runs keyword and semantic search against the same collection.

Each document becomes a 768-dimensional vector. The document matrix has shape `(24, 768)`. Normalization gives each vector a length of approximately one, allowing cosine similarity to be calculated using a dot product.

### Sentence similarity

| Sentence pair | Cosine similarity |
| --- | ---: |
| How do I get my money back? / Requesting a refund for my subscription | 0.871620 |
| How do I get my money back? / How do I reset my password? | 0.808120 |
| Requesting a refund for my subscription / How do I reset my password? | 0.761571 |

### Search by meaning

Query: **Stop charging me every month**

| Method | Top result |
| --- | --- |
| Keyword overlap | No keyword match |
| Semantic search | Cancel your recurring membership (0.7764) |

The relevant document shares no exact words with the query. Semantic search retrieves it by comparing learned representations.

### Retrieval results

The dataset contains 13 answerable queries and two queries with no relevant document. Hit@1 measures whether the expected document appears first; Hit@3 measures whether it appears among the first three results.

| Method | Hit@1 | Hit@3 |
| --- | ---: | ---: |
| Keyword overlap | 4/13 (30.8%) | 5/13 (38.5%) |
| Semantic search | 12/13 (92.3%) | 13/13 (100%) |

These are the results from the completed FP32 experiment. The keyword method counts shared unique words rather than using BM25. Exact scores may vary across environments.

### When retrieval gets it wrong

For the query **I need a break from my membership without ending it**, semantic search returns:

1. Cancel your recurring membership — 0.7865
2. Pause a subscription temporarily — 0.7494
3. Requesting a refund for my subscription — 0.7203

The correct document ranks second. Try the Tokyo flight and Brazil capital queries in the dataset to see how the search behaves when no relevant document exists. The algorithm ranks available documents without a rejection threshold. Cosine similarity is not a probability of correctness.

### Run your own query

```bash
python semantic_search.py --query "How do I get my money back?"
```

The script writes `results.json` after each run, replacing the previous results. Run the full experiment again to restore the complete evaluation. The optional `--plot` flag also saves `embedding_projection.png`, a two-dimensional PCA projection of the document embeddings.

## Experiment 2: Search photographs with text

Create a folder called `photos` inside this lesson directory:

```bash
mkdir photos
```

Copy several photographs into it. Supported formats are JPG, JPEG, PNG, and WebP. You don't need descriptive filenames or captions.

```bash
python image_search.py ./photos "a person at the beach"
python image_search.py ./photos "a woman wearing headphones"
python image_search.py ./photos "a woman wearing a pink dress in a garden"
```

The script opens each image using Pillow, converts it to RGB, encodes it with EmbeddingGemma 2, and normalizes its vector. It then encodes the text query and ranks images by cosine similarity.

In the recorded experiment, 13 photographs produced an image matrix of shape `(13, 768)`. All three queries retrieved the intended photograph at rank one.

| Query | Top match | Cosine similarity |
| --- | --- | ---: |
| A person at the beach | Person surrounded by ocean waves | 0.686349 |
| A woman wearing headphones | Woman wearing headphones outdoors | 0.731971 |
| A woman wearing a pink dress in a garden | Woman in a pink dress in a garden | 0.736697 |

Use queries that describe your own photographs. The script prints the top three filenames and scores, so you can open the corresponding images to inspect the ranking. Personal photographs from the recorded experiment are not required.

## Exercises

1. Write a paraphrase of a support query and compare the keyword and semantic rankings.
2. Search for E402 and E503. Why do both methods retrieve the correct documents?
3. Try a query unrelated to the support dataset. Inspect the scores and explain why a result still appears.
4. Inspect the PCA projection. Remember that the original vectors have 768 dimensions, so the two-dimensional plot cannot preserve every relationship.
5. Search your photographs using an object, a color, and a location. Observe how changing the query changes the ranking.
6. As an extension, modify the code to truncate embeddings to 128 dimensions, renormalize them, and compare retrieval quality.

## Continue learning

Previous lesson: [Week 5 — Neural Networks and Backpropagation](../week-05-neural-networks-backpropagation/README.md).

Next: [Week 7 — Retrieval-Augmented Generation](../week-07-rag/README.md). We'll use document retrieval to supply relevant context to a language model.

[Explore the AI From Scratch course](https://ai-from-scratch-for-beginners.vercel.app/)
