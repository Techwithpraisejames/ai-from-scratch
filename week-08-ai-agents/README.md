# Build your first AI agent with Python and tool calling

**AI From Scratch | Week 8**

Build an expense-tracking assistant that reads a sample ledger, calculates spending and compares expenses against a monthly budget. The language model decides which Python functions to request, receives their results and uses them to answer a question. The Streamlit interface displays every tool call so you can follow the agent's workflow.

[Course website](https://ai-from-scratch-for-beginners.vercel.app/) | [Week 7: Retrieval-Augmented Generation](../week-07-rag/README.md)

## What you'll learn

- Define tools using JSON Schema and connect them to Python functions.
- Give an LLM a way to choose tools based on a natural-language request.
- Execute a tool call and return the result to the model using its call ID.
- Build a bounded agent loop that can execute several tool calls before responding.
- Inspect tool arguments and results in a simple Streamlit interface.

## Architecture

```mermaid
flowchart TD
    Q[User question] --> M[LLM with tool definitions]
    M --> C{Tool requested?}
    C -->|Yes| D[Validate name and arguments]
    D --> T[Run Python function]
    T --> L[Read sample CSV and calculate]
    L --> R[Return result with call ID]
    R --> M
    C -->|No| A[Final answer]
    T --> S[Record tool trace]
    A --> UI[Streamlit]
    S --> UI
```

The OpenAI Responses API receives the question and the available tool schemas. When the model requests a function call, Python validates and runs it. The program returns the result to the model and repeats the process until the model responds with text or reaches the six-call limit. Python calculates the monetary amounts directly from the CSV files.

## Sample data

The ledger contains 54 fictional expenses across six categories and three months (October and November 2026, plus December 1–21, 2026). Amounts are in Nigerian naira. The budgets are sample values for learning, not financial recommendations.

| Category | Sample monthly budget |
| --- | ---: |
| Housing | ₦180,000 |
| Food | ₦95,000 |
| Transport | ₦35,000 |
| Utilities | ₦42,000 |
| Shopping | ₦50,000 |
| Entertainment | ₦18,000 |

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

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your API key:

```dotenv
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-6.2-sol
```

Use a model available to your account that supports function calling in the Responses API. API calls may incur charges. Keep the key out of Git and use the fictional ledger rather than private financial data.

## Run the agent

Use the command-line version to inspect the calls and their results:

```bash
python agent.py "How much did I spend on food in November 2026?"
```

Or launch the Streamlit interface:

```bash
python -m streamlit run app.py
```

Enter a question and expand **Tool calls** to inspect the model's actual requested functions, arguments and returned data. Each question starts a separate agent run.

## Project files

| File | Purpose |
| --- | --- |
| `expense_tools.py` | Loads CSV data, filters transactions, sums spending and calculates budget balances. |
| `agent.py` | Defines tool schemas, validates and dispatches tool calls, and runs the agent loop. |
| `app.py` | Provides a Streamlit chat interface and displays tool traces. |
| `data/transactions.csv` | Sample ledger with 54 transactions. |
| `data/budgets.csv` | Fictional monthly budgets by category. |
| `tests/test_agent.py` | Offline tests for calculations, dispatch and agent control flow. |
| `exercises.md` | Experiment with tool selection and multi-step questions. |

## Testing

```bash
python -m unittest discover -s tests -v
```

The seven offline tests cover exact spending totals, filtering, budget calculations, invalid tool requests, a simulated two-call response, a response without tools and the maximum-call limit. The simulated API tests check application logic; they do not measure a live model's accuracy.

## Try these questions

These are expected values calculated from the sample CSV, for checking your actual model runs.

| Question | Expected result |
| --- | --- |
| How much did I spend on food in November 2026? | ₦115,500 across six expenses. |
| Did I exceed my food budget in November 2026? | ₦20,500 over the ₦95,000 budget. |
| Compare my food spending in October and November 2026. | ₦78,000 vs ₦115,500, an increase of ₦37,500. |
| Which category besides housing had the highest spending in November 2026? List the transactions in that category. | Food (₦115,500), with six matching expenses. |
| Which categories were over budget in November 2026? | Food by ₦20,500; shopping by ₦16,000; entertainment by ₦1,500. |
| What did I spend on food in September 2026? | No September records are available. |

A model may choose different valid tools or call sequences. Compare the answer with the actual tool results rather than assuming one fixed sequence.

## Next steps

Try the [exercises](exercises.md), change the sample budget, or add another read-only tool. Review [OpenAI's function-calling guide](https://developers.openai.com/api/docs/guides/function-calling) for the underlying API pattern.
