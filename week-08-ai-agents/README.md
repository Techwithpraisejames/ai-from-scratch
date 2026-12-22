# Build your first AI agent with Python and tool calling

**AI From Scratch | Week 8**

Build a conversational expense tracker that records expenses, manages monthly budgets and answers spending questions. An LLM selects Python tools, SQLite stores records, and Streamlit provides an assistant, a spending overview and a transaction history. An optional Mistral Voxtral 3.1 transcription feature lets you speak a request and review the transcript before submitting it.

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
    V[Microphone] --> X[Voxtral transcription]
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
| `get_transactions` | List expenses by month and optional category. |
| `get_spending_summary` | Calculate totals, counts and category breakdowns. |
| `set_budget` | Create or update a category budget for one month. |
| `get_budget_status` | Compare recorded spending with configured budgets. |

Amounts are stored as integer cents and returned as exact decimal strings in US dollars (USD). The application does not perform currency conversions. SQL handles data storage and aggregation; the LLM handles interpretation and tool selection.

## Workspaces and interface

**Demo** starts with 54 sample expenses from October 1 through December 21, 2026, and sample budgets. **My expenses** starts empty. Each workspace has a separate local SQLite file; the CSV files only seed the Demo workspace once. Clearing the chat preserves the database.

The interface has three views:

- **Assistant:** chat, a compact monthly summary, and optional voice input.
- **Overview:** category spending and monthly budget balances.
- **Transactions:** filterable transaction history.

The report-month selector controls dashboard metrics; natural-language relative dates such as "today" and "this month" use the machine's current date.

The USD sample values are independently constructed demo prices, not converted NGN values. The application uses new `demo-usd.sqlite3` and `personal-usd.sqlite3` files. If you used an earlier NGN version, your old databases are preserved and are not silently relabeled or imported.

The sample data is fictional and intended for learning. SQLite stays local, but chat messages and relevant tool results go to the OpenAI API. Optional voice recordings go to Mistral for transcription. Avoid using sensitive personal information or financial credentials in the demo. This is a single-user local application.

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

# Optional voice input
MISTRAL_API_KEY=
MISTRAL_TRANSCRIBE_MODEL=voxtral-mini-transcribe-3-1
```

Use a model available to your account that supports Responses API function calling. The API providers may charge for requests. Keep API keys and generated database files out of version control. SQLite is part of Python's standard library.

## Run the app

```bash
python -m streamlit run app.py
```

Select **Demo**, choose **December 2026**, and start in the **Assistant** view. Expand **Tool calls** below an answer to inspect arguments and results. Switch to Overview or Transactions to see the same database from a different view.

### Optional voice input with Voxtral 3.1

Get a Mistral API key using the [transcription quickstart](https://docs.mistral.ai/studio/audio/speech-to-text/quickstarts/transcribe-a-file) and put it in `.env`. Restart Streamlit. In Assistant, expand **Use your voice**, record a short message, click **Transcribe**, review or edit the transcription, then click **Send message**.

`voice.py` calls the [Mistral file transcription endpoint](https://docs.mistral.ai/api/endpoint/audio/transcriptions) with the recorded WAV file. The default `voxtral-mini-transcribe-3-1` model is part of the [Voxtral 3.1 release](https://docs.mistral.ai/resources/release-notes/2026-12-21-voxtral-3-1-audio-family). The reviewed text uses the existing agent loop; no financial write occurs merely from recording or transcribing audio. This is a record-transcribe-review workflow rather than live speech-to-speech streaming. Text chat works without a Mistral key.

The command-line version remains available:

```bash
python agent.py "How much did I spend on food in November?"
python agent.py --personal "I spent 12 dollars on lunch today."
```

## Project files

| File | Purpose |
| --- | --- |
| `expense_tools.py` | SQLite initialization, amount and date validation, and the five tools. |
| `agent.py` | Tool schemas, validation, dispatch, context and the agent loop. |
| `app.py` | Streamlit interface, summary, navigation, chat and voice review. |
| `voice.py` | Optional Mistral transcription request. |
| `.streamlit/config.toml` | Application theme. |
| `data/transactions.csv` | Initial USD demo transactions. |
| `data/budgets.csv` | Initial USD demo budgets. |
| `data/demo-usd.sqlite3` | Generated demo database, ignored by Git. |
| `data/personal-usd.sqlite3` | Generated personal database, ignored by Git. |
| `tests/` | Tests for storage, tool execution, UI and transcription. |
| `exercises.md` | Practice tasks. |

## Testing

```bash
python -m unittest discover -s tests -v
```

The recorded development run passed 21 tests. Tests cover exact totals, batch writes, persistent state, workspace isolation, duplicate tools, argument validation, the agent loop, navigation, dashboard refresh, speech transcription request handling and transcript review before submitting a write. Model and transcription API responses are mocked; live API tests are still required.

### Try it yourself

Start with a fresh USD Demo workspace and choose December 2026. The initial December total is $1,964 across 18 recorded expenses.

| Natural request | Expected result |
| --- | --- |
| I spent $12 on lunch and $10 on a ride today. How much is left in my transport budget? | If recorded on December 22, 2026: two new transactions; December total $1,986; transport balance $2. |
| Make my transport budget $150 for this month. How much do I have left? | December transport budget becomes $150; $32 remains. |
| How much did I spend on food in October compared to November? | $263 vs $378, an increase of $115. |
| Apart from rent, what did I spend the most on in November? Show me those expenses. | Food, $378 across six transactions. |
| Did I spend anything on food in September? | No recorded September expenses. |

The first two prompts assume the current month is December 2026. For a reproducible run on another date, say "on December 22, 2026" and "for December 2026" explicitly. Restart Streamlit and verify that the new records and budget persist. For voice verification, open a fresh Demo workspace, speak the first request, review the transcript, submit it and check the resulting amount and tool trace.

To start the Demo workspace again from the original seed, stop Streamlit, back up `data/demo-usd.sqlite3` under a new filename and restart. Do not reset your personal database.

## Next steps

Complete the [exercises](exercises.md) and explore the [OpenAI function-calling guide](https://developers.openai.com/api/docs/guides/function-calling).
