# Build your first AI agent with Python and tool calling

**AI From Scratch | Week 8**

Build a conversational expense tracker that records transactions, creates monthly category budgets, calculates spending, and answers questions using the OpenAI Responses API. The language model selects Python tools; SQLite stores the records and performs the persistence layer. Streamlit displays a live dashboard and the agent's actual tool calls.

[Course website](https://ai-from-scratch-for-beginners.vercel.app/) | [Week 7: Retrieval-Augmented Generation](../week-07-rag/README.md)

## What you'll learn

- Define functions with strict JSON schemas and expose them as LLM tools.
- Extract structured information from a natural-language request.
- Execute validated read and write operations against a local SQLite database.
- Return tool results to the model and repeat until it answers.
- Maintain conversation context and persistent application state.
- Inspect the agent's tool arguments, results and resulting dashboard updates.

## How the agent works

```mermaid
flowchart TD
    Q[User message and recent conversation] --> M[LLM with tool schemas]
    M --> C{Tool requested?}
    C -->|Yes| V[Validate arguments and dispatch]
    V --> R[Record expenses / set budget]
    V --> S[Read transactions / summarize / check budget]
    R --> D[(SQLite)]
    D --> S
    R --> O[Tool result with call ID]
    S --> O
    O --> M
    R --> T[Tool trace]
    S --> T
    C -->|No| A[Final answer]
    A --> UI[Streamlit chat and dashboard]
    T --> UI
    D --> UI
```

The model receives the request and available tool descriptions. If it returns a call, the application dispatches one of the five registered Python functions and sends the result back with the matching call ID. The model can request another tool based on that result. Python checks tool arguments, uses parameterized SQL statements, and limits each agent run to six tool calls.

### The five tools

| Tool | Responsibility |
| --- | --- |
| `record_expenses` | Save one or more expenses as a single database transaction. |
| `get_transactions` | List recorded expenses by month and optional category. |
| `get_spending_summary` | Calculate totals, transaction counts and category breakdowns. |
| `set_budget` | Create or update one category budget for a specific month. |
| `get_budget_status` | Compare actual recorded spending with configured budgets. |

The amounts are stored as integer kobo and returned as exact decimal strings in NGN. SQLite handles storage and aggregation. The LLM interprets language and selects tools rather than having to perform the ledger calculations itself.

## Two workspaces

- **Demo:** starts with 54 sample transactions (October and November 2026, plus December 1–21, 2026) and monthly budgets from `data/transactions.csv` and `data/budgets.csv`.
- **My expenses:** starts empty. Enter expenses and budgets through chat.

Each workspace has a separate SQLite database created automatically on first use. The CSV files only seed the demo database once; they are not used as the active ledger. New expenses and budgets survive application restarts. Clearing the chat does not clear records. Dates are flexible and budgets apply to the selected calendar month rather than recurring automatically.

The sample records and budgets are fictional. Use sample data while learning. The SQLite file stays local, but chat messages and relevant tool results are sent to the model provider; do not use private financial information or bank credentials in the demo. This is a single-user local application, with no bank integration or authentication.

## Setup

Clone the repository and enter the lesson directory:

```bash
git clone https://github.com/Techwithpraisejames/ai-from-scratch.git
cd ai-from-scratch/week-08-ai-agents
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

Copy `.env.example` to `.env` and fill in your API key:

```dotenv
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-6.2-sol
```

Use a model available to your account that supports function calling in the Responses API. API calls may incur charges. SQLite is included in Python's standard library, so no database server is required. Keep your API key and generated database files out of version control.

## Run the application

```bash
python -m streamlit run app.py
```

Select **Demo** and choose **2026-12** in the report-month selector. The dashboard reads from the same database used by the agent, so successful writes appear automatically. Expand **Tool calls** below each answer to inspect the function names, arguments and results. Switch to **My expenses** to start your own separate ledger.

The command-line version is also available:

```bash
python agent.py "How much did I spend on food in November 2026?"
python agent.py --personal "Record 3500 naira for lunch today."
```

## Project files

| File | Purpose |
| --- | --- |
| `expense_tools.py` | Creates SQLite tables, validates amounts and dates, seeds data, and implements the five functions. |
| `agent.py` | Defines tools, validates and dispatches requests, retains recent conversation and executes the agent loop. |
| `app.py` | Displays a Streamlit dashboard, chat interface, workspace selector and tool traces. |
| `data/transactions.csv` | Initial demo transactions. |
| `data/budgets.csv` | Initial demo monthly budgets. |
| `data/demo.sqlite3` | Generated demo database, ignored by Git. |
| `data/personal.sqlite3` | Generated personal database, ignored by Git. |
| `tests/test_agent.py` | Offline tests for storage, calculations, validation, tool dispatch and control flow. |
| `tests/test_app.py` | Streamlit smoke tests with a mocked model. |
| `exercises.md` | Practice and extension tasks. |

## Test the application

```bash
python -m unittest discover -s tests -v
```

The recorded development run passed 16 offline tests, including two Streamlit smoke tests. They cover batch writes, exact totals, persistence, workspace separation, input validation, budget updates, duplicate-call handling, follow-up context, the six-call limit and dashboard refresh. Model responses are mocked; a live API run is required to check natural-language interpretation and actual tool selection.

### Manual verification

The following figures are expected database results, not recorded live model responses. Use a fresh demo workspace and run these requests in order, with the dashboard set to December 2026.

| Request | Expected result |
| --- | --- |
| Record ₦3,500 for lunch and ₦1,500 for transport on December 22, 2026. After saving them, how much remains in my December transport budget? | Two new transactions; December total becomes ₦416,000 with 20 transactions. Transport spending is ₦34,500, leaving ₦500. |
| Set my December 2026 transport budget to ₦40,000 and tell me how much remains. | Updated budget is ₦40,000. Remaining amount is ₦5,500. |
| Compare my food spending in October and November 2026. | October: ₦78,000. November: ₦115,500. Increase: ₦37,500. |
| Which category besides housing had the highest spending in November 2026? Show its individual transactions. | Food, ₦115,500 across six transactions. |
| How much did I spend on food in September 2026? | No September expenses have been recorded. |
| Restart the app and return to Demo, December 2026. | The two new expenses and updated transport budget remain saved. |

Tool sequences may vary. Confirm that write operations occurred only in response to the intended requests, that every reported amount matches the tool output, and that the dashboard reflects saved changes.

To repeat the demo from its original seed, stop Streamlit, back up `data/demo.sqlite3` under a new name, and restart the application. Never reset the personal database to repeat a demo. A new demo database will be seeded automatically.

## Next steps

Complete the [exercises](exercises.md) and explore the [OpenAI function-calling guide](https://developers.openai.com/api/docs/guides/function-calling).
