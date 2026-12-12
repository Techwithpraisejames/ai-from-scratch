# Build a RAG application from scratch with Python and Streamlit

**AI From Scratch | Week 7**

Build a company knowledge assistant that answers questions using 50 fictional company policies and displays the passages behind its answers. This lesson extends Week 6's semantic search pipeline into retrieval-augmented generation (RAG), using EmbeddingGemma 2, NumPy, the OpenAI API and Streamlit without LangChain or an external vector database.

[Course website](https://ai-from-scratch-for-beginners.vercel.app/) | [Week 6: Embeddings and Semantic Search](../week-06-embeddings-semantic-search/README.md)

## What you'll learn

- Split documents into overlapping chunks and build a persistent vector index.
- Encode questions and retrieve relevant passages using cosine similarity.
- Construct a prompt with numbered evidence and generate grounded answers.
- Build a Streamlit chat interface with inspectable source passages.

## Architecture

```mermaid
flowchart TD
    A[50 Markdown documents] --> B[Overlapping chunks]
    B --> C[EmbeddingGemma 2]
    C --> D[Local vector index]
    B --> E[Chunk text and metadata]
    Q[User question] --> F[Query embedding]
    F --> G[Cosine similarity and top-5 retrieval]
    D --> G
    E --> G
    G --> H[Numbered evidence and question]
    Q --> H
    H --> I[OpenAI Responses API]
    I --> J[Streamlit answer]
    G --> K[Retrieved passages]
```

Ingestion runs ahead of question answering. Each document is split into chunks of up to 100 whitespace-separated words with 20 words of overlap. The document embeddings are normalized and stored in `index/vectors.npy`; the matching text, IDs and source paths are stored in `index/chunks.json`.

At query time, the same embedding model encodes the question. A dot product between normalized vectors gives cosine similarity scores. The five highest-scoring passages are formatted as numbered evidence and sent with the question to the generation model. Streamlit displays the answer and the retrieved passages.

## Knowledge base

| Department | Documents |
| --- | ---: |
| HR | 10 |
| Engineering | 12 |
| Security | 8 |
| Finance | 8 |
| Operations | 7 |
| Product | 5 |
| **Total** | **50** |

All policies are fictional and intended for learning.

## Setup

Clone the repository and enter the lesson directory:

```bash
git clone https://github.com/Techwithpraisejames/ai-from-scratch.git
cd ai-from-scratch/week-07-rag
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

The recorded local run used Python 3.13.7 in a dedicated virtual environment.

Copy `.env.example` to `.env` and set:

```dotenv
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-6.2-sol
```

Use a generation model available to your account that supports the Responses API. Keep your API key out of version control. The first embedding model load requires a download and any applicable Hugging Face access. Embeddings run locally; answer generation sends the retrieved text and question to OpenAI and may incur API charges.

## Build the index

```bash
python ingest.py
```

Recorded output:

```text
Indexed 303 chunks from 50 documents
```

The generated index is also included in this repository. Re-run ingestion whenever you change the documents or embedding configuration, and restart the app to reload the index.

## Run the application

Try the command-line interface:

```bash
python rag.py "Can I carry unused annual leave into next year?"
```

Or launch the Streamlit interface:

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal. Enter a question about the company handbook and expand **Retrieved passages** to inspect the evidence. Chat history is displayed within the session; each question is processed independently.

## Project files

| File | Purpose |
| --- | --- |
| `ingest.py` | Loads Markdown files, creates overlapping chunks, generates normalized document embeddings and saves the index. |
| `rag.py` | Loads the index, embeds queries, ranks passages, constructs prompts and generates answers. |
| `app.py` | Caches resources, manages chat messages and displays answers and retrieved evidence. |
| `documents/` | Fictional company handbook organized by department. |
| `index/` | Saved vectors and matching chunk metadata. |
| `tests/` | Offline automated checks. |
| `exercises.md` | Manual retrieval and answer evaluation exercises. |

## Testing

```bash
python -m pytest -v
```

All three automated tests passed in the recorded local run: corpus validation, chunk overlap and retrieval ranking using synthetic embeddings.

### Recorded application results

The following six questions were tested through the final Streamlit interface. Results are summaries of the recorded answers, not hypothetical outputs.

| Question | Observed answer | Evidence |
| --- | --- | --- |
| How many annual leave days do full-time employees receive, and what happens to unused leave at the end of the year? | 24 working days, prorated for new hires; up to five unused days carry forward until March 31. | `hr/annual-leave.md` |
| Can I get an external screen for my home office? How much can I spend, and what do I need to do before buying one? | A shared $350 equipment allowance every two years; submit an IT ticket before purchase with equipment and cost details. | `security/equipment.md` |
| I just joined the company as a remote software engineer. How can I get a monitor for my home office, and what requirements must I meet before accessing production systems? | Equipment allowance and IT ticket; staging access first, security training, manager approval, Security-reviewed ticket, individual account, MFA and 90-day expiry unless renewed. | Equipment, onboarding and production-access policies. |
| I've been working at the company for four months, and I'm expecting a child. Am I eligible for paid parental leave? What options are available to me? | Six months of continuous service required; HR confirms eligibility at the anticipated leave date. Paid leave is 16 weeks for primary caregivers or four weeks for secondary caregivers if eligible. Unpaid leave and a separate annual leave request are possible. | Parental and annual leave policies. |
| It's Friday, and we've discovered a critical bug in production. Can I deploy a fix today, and what approvals and checks do I need before deploying? | Emergency deployment permitted with incident commander approval and retrospective review; passing CI, independent review, rollout readiness, authorized access and baseline health checks still apply. | Deployment and code review policies. |
| Does the company pay for employees' children's school fees? If so, how much can I claim annually, and how do I apply? | Insufficient evidence to establish the benefit, claim limit or application process. The $600 learning allowance is for employees' own approved professional development. | Learning allowance policy. |

These examples demonstrate direct retrieval, semantic matching, cross-document synthesis, eligibility reasoning, policy exceptions and abstention when evidence is insufficient. In the recorded run, two answers omitted additional policy details: the applicable prior manager approval threshold for expenses above $250, and the exact two-approval requirement for authentication or payment changes. Those details were not present in the retrieved passages. This is a manual demonstration, not a formal retrieval or accuracy benchmark.

## Optional hosting

The application can be used locally. If you want to explore online hosting, see the [Streamlit Community Cloud deployment documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud). Configure API credentials through the hosting platform's secrets mechanism and ensure the environment has sufficient resources to load the embedding model. Cloud deployment is not required for this lesson.

## Next steps

Try the exercises in [exercises.md](exercises.md), experiment with chunk size, overlap and the number of retrieved passages, or replace the fictional handbook with your own non-sensitive documents.

Previous lesson: [Embeddings and Semantic Search](../week-06-embeddings-semantic-search/README.md).
