# How Machine Learning Models Learn: Spam Classification

**AI From Scratch | Week 2**

Train a real machine-learning classifier on labeled emails using scikit-learn. This lesson replaces Week 1's manually written phrase rule with a model that learns statistical associations between words and labels.

[Watch the video lesson](https://youtu.be/bJuibUsvf2s?si=RH26q3ViE8-hMHgL) | [Course website](https://ai-from-scratch-for-beginners.vercel.app/)

## What you'll learn

- Prepare labeled training and test examples.
- Convert text into numerical word-count features.
- Train a multinomial Naive Bayes classifier.
- Evaluate predictions using accuracy and a confusion matrix.

## Architecture

```mermaid
flowchart TD
A[44 labeled emails] --> B[32 training examples]
    A --> C[12 held-out test examples]
    B --> D[CountVectorizer fit]
    D --> E[MultinomialNB fit]
    C --> F[Transform using learned vocabulary]
    E --> G[Predict labels]
    F --> G
    G --> H[Accuracy and confusion matrix]
```

The pipeline fits the vectorizer and classifier together on training examples only. The test set is reserved for evaluation.

## Dataset

| Split | Examples |
| --- | ---: |
| Training | 32 |
| Held-out test | 12 |
| Total | 44 |

Each CSV row contains a split, a label (`spam` or `ham`) and message text. The loader validates columns, labels, nonempty splits and duplicate messages across splits.

## Setup and run

Install Python **3.10 or later**. Run these commands from the `week-02-how-models-learn` folder.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python train_spam_classifier.py
```

### Windows (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python train_spam_classifier.py
```

If PowerShell prevents activation, you can invoke `.venv\Scripts\python.exe` directly for installation and execution.


## How the classifier works

| Component | Purpose |
| --- | --- |
| `load_examples()` | Reads and validates the fixed CSV split. |
| `CountVectorizer` | Learns a training vocabulary and converts messages to word counts. |
| `MultinomialNB` | Learns label-related patterns from those features. |
| `fit()` | Trains the pipeline on labeled training messages. |
| `predict()` | Predicts labels for held-out or new messages. |
| `accuracy_score()`, `confusion_matrix()` | Compare predictions with known test labels. |

## Recorded results

| Metric | Result |
| --- | ---: |
| Training examples | 32 |
| Test examples | 12 |
| Test accuracy | 100% (12/12) |

The fixed split makes this example deterministic. The dataset is small and fictional, so this result does not establish production spam-filter performance. Additional unlabeled predictions printed by the script are excluded from test accuracy.

## Project files

| File | Purpose |
| --- | --- |
| [data/emails.csv](data/emails.csv) | Labeled training and test examples. |
| [train_spam_classifier.py](train_spam_classifier.py) | Training, evaluation and inference. |
| [requirements.txt](requirements.txt) | Python dependency. |
| [exercises.md](exercises.md) | Follow-up experiments. |

## Next steps

Try the [exercises](exercises.md), inspect false positives and false negatives if they occur, and compare predictions for new messages with Week 1's rule.

## Continue learning

Previous: [Week 1](../week-01-ai-fundamentals/README.md).

Next: [Week 3](../week-03-how-llms-work/README.md).

[Course website](https://ai-from-scratch-for-beginners.vercel.app/)
