# Build your first AI agent with Python and tool calling

**AI From Scratch | Week 8**

Build a conversational expense tracker that records income and expenses, manages monthly budgets and answers questions about spending and cash flow. An LLM selects Python tools, SQLite stores records, and Streamlit provides an assistant, a spending overview and a transaction history. An optional VoxNexus speech recognition feature lets you speak a request, transcribe it locally and review the transcript before submitting it.

[Course website](https://ai-from-scratch-for-beginners.vercel.app/) | [Week 7: Retrieval-Augmented Generation](../week-07-rag/README.md)

## What you'll learn

- Expose Python functions to an LLM with strict JSON schemas.
- Extract structured information from natural language.
- Perform validated reads and writes against SQLite.
- Return tool results to the model and repeat until it answers.
- Separate application state from conversation state.
- Optionally transcribe microphone recordings and route the reviewed text through the same agent.

## Architecture

```mermaid
flowchart TD
    Q[Typed message] --> M[LLM]
    V[Microphone] --> X[VoxNexus local ASR]
    X --> Y[Review transcript]
    Y --> M
    M --> C{Tool requested?}
    C -->|Yes| F[Validate and execute Python tool]
    F --> D[(SQLite database)]
    D --> R[Tool result with call ID]
    R --> M
    F --> T[Inspectable tool trace]
    C -->|No| A[Final answer]
    A --> UI[Streamlit]
    T --> UI
    D --> UI
```

The OpenAI Responses API receives the user's message, recent conversation and registered tool schemas. The model selects a tool and supplies arguments. Python validates and executes the request, then returns its result using the matching call ID. The model can request another tool as needed. The loop is limited to six tool calls per request.

| Tool | Responsibility |
| --- | --- |
| `record_expenses` | Save reported expenses as one database transaction. |
| `record_income` | Save reported income, including salary or freelance payments. |
| `get_income` | List and total income received in a month. |
| `get_cash_flow` | Calculate monthly income, expenses, net cash flow and percentage of income spent. |
| `get_transactions` | List expenses by month and optional category. |
| `get_spending_summary` | Calculate totals, counts and category breakdowns. |
| `set_budget` | Create or update a category budget for one month. |
| `get_budget_status` | Compare recorded spending with configured budgets. |

Amounts are stored as integer cents and returned as exact decimal strings in US dollars (USD). The application does not perform currency conversions. SQL handles data storage and aggregation; the LLM handles interpretation and tool selection.

## Workspaces and interface

**Demo** starts with 54 sample expenses from October 1 through December 21, 2026, three monthly salary entries of $3,200 each and sample budgets. **My finances** starts empty. Each workspace has a separate local SQLite file; the CSV files only seed the Demo workspace once. Starting a new chat preserves the database. Existing USD databases gain the income table automatically; previously recorded expenses and budgets are preserved.

The interface has three views:

- **Chat:** a continuous conversation, a composer at the bottom, optional voice input and expandable tool traces.
- **Overview:** income, expenses, net cash flow, share of income spent, category spending and monthly budget balances.
- **Transactions:** filterable history of income and expenses.

The sidebar month selector controls the reports; natural-language relative dates such as "today" and "this month" use the machine's current date.

The USD sample values are independently constructed demo prices, not converted NGN values. The application uses new `demo-usd.sqlite3` and `personal-usd.sqlite3` files. If you used an earlier NGN version, your old databases are preserved and are not silently relabeled or imported.

The sample data is fictional and intended for learning. SQLite stays local, but chat messages and relevant tool results go to the OpenAI API. Optional voice recordings are transcribed locally by VoxNexus. Only the reviewed text, not the recording, is passed to the agent. Avoid using sensitive personal information or financial credentials in the demo. This is a single-user local application.

## Setup

```bash
git clone https://github.com/Techwithpraisejames/ai-from-scratch.git
cd ai-from-scratch/week-08-ai-agents
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your credentials:

```dotenv
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-6.2-sol
```

Use a model available to your account that supports Responses API function calling. OpenAI may charge for requests. Keep API keys and generated database files out of version control. SQLite is part of Python's standard library.

## Run the app

```bash
python -m streamlit run app.py
```

Select **Demo** and start in **Chat**. Choose **December 2026** in the sidebar when viewing Overview or Transactions. Expand **View tool calls** below an answer to inspect arguments and results. Switch to Overview or Transactions to see the same database from a different view.

### Optional local voice input with VoxNexus

Text chat works without the voice dependencies. To enable voice input:

1. Open the [VoxNexus-ASR-en-24M-v1 model page](https://huggingface.co/voxnexusai/VoxNexus-ASR-en-24M-v1) and request access after reviewing the model's terms. You need a Hugging Face account and read token for the initial download.
2. Install the optional runtime and download the model:

```bash
python -m pip install -r requirements-voice.txt
hf auth login
python download_voice_model.py
```

Paste your Hugging Face token at the login prompt, not into your source code. The download script retrieves the publisher's full-context INT8 ONNX files (about 30 MiB) and checks their SHA-256 hashes. The files live under `models/voxnexus/offline-int8/`, which Git ignores. No Mistral key is necessary.

3. Restart Streamlit. Expand **Use your voice** in Chat, record a short English message (up to 60 seconds) and stop recording. VoxNexus transcribes it automatically; review or edit the transcription, then click **Send message**. If transcription fails, use **Retry transcription** or record another clip.

`voice.py` reads the 16 kHz mono WAV recording, normalizes its samples and runs `sherpa_onnx.OfflineRecognizer` on the CPU. The recognizer is cached so it does not reload for every message. A recording fingerprint prevents repeated transcription during Streamlit reruns or transcript edits. It uses the full-context quantized export, which is suitable for completed recordings. No audio is sent to a cloud transcription service, and no financial write occurs merely from recording or transcribing audio. The reviewed text goes through the same OpenAI agent loop as typed messages. This is a record-transcribe-review flow rather than live speech-to-speech streaming.

**Powered by VoxNexus.** The model is distributed under the [VoxNexus ASR Community License 1.0](https://huggingface.co/voxnexusai/VoxNexus-ASR-en-24M-v1#license). Review the terms; the publisher requires registration before commercial use and attribution. The inference runtime has its own license.

The command-line version remains available:

```bash
python agent.py "How much did I spend on food in November?"
python agent.py --personal "I spent 12 dollars on lunch today."
```

## Project files

| File | Purpose |
| --- | --- |
| `expense_tools.py` | SQLite initialization, amount and date validation, and the eight tools. |
| `agent.py` | Tool schemas, validation, dispatch, context and the agent loop. |
| `app.py` | Streamlit interface, summary, navigation, chat and voice review. |
| `voice.py` | Local VoxNexus audio decoding and transcription. |
| `download_voice_model.py` | Download the official weights and verify checksums. |
| `requirements-voice.txt` | Optional local inference and model download dependencies. |
| `.streamlit/config.toml` | Application theme. |
| `data/transactions.csv` | Initial USD demo transactions. |
| `data/income.csv` | Initial USD demo income. |
| `data/budgets.csv` | Initial USD demo budgets. |
| `data/demo-usd.sqlite3` | Generated demo database, ignored by Git. |
| `data/personal-usd.sqlite3` | Generated personal database, ignored by Git. |
| `tests/` | Tests for storage, tool execution, UI and transcription. |
| `exercises.md` | Practice tasks. |

## Testing

```bash
python -m unittest discover -s tests -v
```

Tests cover income and expense writes, exact cash-flow totals, safe database migration, batch writes, persistent state, workspace isolation, duplicate tools, argument validation, the agent loop, navigation, empty-state composer, conversation history, dashboard refresh, WAV validation, offline recognizer configuration, model checksum verification, automatic transcription when a recording completes, retry handling, and transcript review before submitting a write. OpenAI responses and VoxNexus decoding are mocked; real model and microphone tests are still required after downloading the gated weights.

### Try it yourself

Start with a fresh USD Demo workspace and choose December 2026. The initial December totals are $3,200 in income and $1,964 across 18 recorded expenses, leaving $1,236 in recorded net cash flow. Cash flow describes recorded money received less recorded money spent, rather than the balance of a bank account.

| Natural request | Expected result |
| --- | --- |
| I spent $12 on lunch and $10 on a ride today. How much is left in my transport budget? | If recorded on December 22, 2026: two new transactions; December total $1,986; transport balance $2. |
| Make my transport budget $150 for this month. How much do I have left? | December transport budget becomes $150; $32 remains. |
| How much did I spend on food in October compared to November? | $263 vs $378, an increase of $115. |
| Apart from rent, what did I spend the most on in November? Show me those expenses. | Food, $378 across six transactions. |
| Did I spend anything on food in September? | No recorded September expenses. |

The first two prompts assume the current month is December 2026. For a reproducible run on another date, say "on December 22, 2026" and "for December 2026" explicitly. Restart Streamlit and verify that the new records and budget persist. For voice verification, open a fresh Demo workspace, speak the first request, review the transcript, submit it and check the resulting amount and tool trace.

To test income and expenses together, use **My finances** with no prior records. Say or type “I received $10,000 in salary on December 22, 2026, and spent $500 on food, $1,500 on a laptop and $300 on groceries that day.” The expected result is one income entry and three expense entries. Ask “How much of my income did I spend in December 2026?” and verify $10,000 in income, $2,300 in expenses, $7,700 in net cash flow and 23% spent. If your expenses were previously saved, enter only the income to avoid duplicates.

To start the Demo workspace again from the original seed, stop Streamlit, back up `data/demo-usd.sqlite3` under a new filename and restart. Do not reset your personal database.

## Next steps

Complete the [exercises](exercises.md) and explore the [OpenAI function-calling guide](https://developers.openai.com/api/docs/guides/function-calling).
