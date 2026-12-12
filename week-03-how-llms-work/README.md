# How Large Language Models Work: Tokens and Text Generation

**AI From Scratch | Week 3**

Run the pretrained HuggingFaceTB/SmolLM2-135M model locally and inspect how a language model converts text into tokens, calculates next-token probabilities and generates text through different decoding strategies.

[Watch the video lesson](https://youtu.be/2D8bazmxERg) | [Course website](https://ai-from-scratch-for-beginners.vercel.app/)

## What you'll learn

- Inspect token pieces and numerical IDs.
- Convert next-token logits into probabilities using softmax.
- Compare greedy decoding and probabilistic sampling.
- Understand how temperature affects sampling.

## Architecture

```mermaid
flowchart TD
A[Prompt] --> B[Tokenizer and token IDs]
    B --> C[Pretrained causal language model]
    C --> D[Next-token logits]
    D --> E[Softmax probabilities]
    E --> F[Greedy or sampled token]
    F --> G[Append token to sequence]
    G --> C
    G --> H[Decode generated text]
```

The model runs on CPU in evaluation mode. This lesson performs inference, not training or attention-weight inspection.

## Setup

- Python **3.10–3.12**, 64-bit, and VS Code with the Python extension.
- Internet access **on the first run** to download the public model/tokenizer files (several hundred MB in total, depending on the downloaded files); later runs reuse the local Hugging Face cache.
- Sufficient free disk space and RAM for Python, PyTorch, and the model. CPU execution is intentional, so the first load and generation may take some time.

The pinned versions are intended to reproduce this lesson. Installation depends on your OS and Python version.

## Setup in VS Code

Clone or download the repository, open the `week-03-how-llms-work` folder in VS Code, and open **Terminal → New Terminal**. All commands below assume your terminal is inside this folder.

### Windows (PowerShell)

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe explore_language_model.py
```

If you have Python 3.10 or 3.12 instead of 3.11, replace `py -3.11` with your installed version (for example `py -3.12`). These commands do not require PowerShell script activation.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python explore_language_model.py
```

If `python3` points to an unsupported version, use an installed Python 3.10–3.12 executable to create the environment.

### VS Code interpreter

Use **Ctrl+Shift+P** (or **Cmd+Shift+P** on macOS) → **Python: Select Interpreter** → choose the Python executable inside `.venv`. Run the script from the integrated terminal. Avoid installing dependencies globally.


## Recorded experiment

Default prompt: `The future of artificial intelligence is`

### Tokenization

The recorded tokenizer returned six token IDs: `504, 1774, 282, 6416, 5290, 314`. Token boundaries depend on the tokenizer.

### Next-token probabilities

| Candidate (leading space omitted) | Probability |
| --- | ---: |
| a | 5.68% |
| not | 4.39% |
| uncertain | 3.55% |
| still | 3.33% |
| to | 3.08% |

These are the five highest-ranked candidates, not the entire probability distribution.

### Decoding comparison

| Method | Recorded continuation excerpt |
| --- | --- |
| Greedy | The future of artificial intelligence is a question that is still being debated. |
| Sampling (seed 42, temperature 0.8) | The future of artificial intelligence is a matter of great interest. By 2030, 70 percent of jobs will require AI skills, |

The jobs claim is generated text, not a verified statistic. Exact outputs can vary with model revisions, platforms and library versions.

## Project files

| File | Purpose |
| --- | --- |
| [explore_language_model.py](explore_language_model.py) | Loads the model, inspects tokens and probabilities, and compares decoding methods. |
| [requirements.txt](requirements.txt) | Pinned dependencies. |
| [exercises.md](exercises.md) | Reproducible experiments. |
| [.gitignore](.gitignore) | Excludes local environment and cache artifacts. |

## Run your own experiment

Windows:

```powershell
.venv\Scripts\python.exe explore_language_model.py --prompt "Once upon a time" --seed 7 --temperature 1.2
```

macOS / Linux (with the virtual environment active):

```bash
python explore_language_model.py --prompt "Once upon a time" --seed 7 --temperature 1.2
```

Other supported flags: `--max-new-tokens 40`, `--seed 123`, `--temperature 0.5`. Higher temperature generally flattens the sampling distribution; lower positive temperature sharpens it. **Temperature has no effect on the greedy run.**

## Troubleshooting

- **`No module named transformers` / `torch`:** Select the `.venv` interpreter and install from `requirements.txt` using that interpreter.
- **`py -3.11` not found:** Install Python 3.11 (64-bit) or use an installed supported Python version.
- **Download or connection error:** Check your internet connection and retry. The first run must download model files from Hugging Face.
- **Low disk space / memory:** Close memory-heavy apps and ensure you have room for the model and Python packages.
- **Unexpected text:** Generated text can be repetitive, incomplete, or inaccurate. Preserve it as actual evidence rather than editing the output for the tutorial.
- **Unsupported environment:** The standard installation may not work on every processor/OS combination. Report your OS, Python version, and complete error before changing dependencies.


## Next steps

Complete the [exercises](exercises.md). Record the model revision and package versions if you need strict reproducibility. The compact model is intended to illustrate generation mechanics rather than serve as a production assistant.

## Continue learning

Previous: [Week 2](../week-02-how-models-learn/README.md).

Next: [Week 4](../week-04-prompt-engineering/README.md).

[Course website](https://ai-from-scratch-for-beginners.vercel.app/)
