# AI vs. Machine Learning vs. Deep Learning

**AI From Scratch | Week 1**

Explore the difference between manually programmed rules and systems that learn from data by building a simple Python spam detector.

[Watch the video lesson](https://youtu.be/1YDNWFDSLgU) | [Course website](https://ai-from-scratch-for-beginners.vercel.app/)

## What you'll learn

- Distinguish AI, machine learning, deep learning and generative AI.
- Understand how a rule-based classifier makes decisions.
- Recognize when learning from examples can help.

## The AI hierarchy

```mermaid
flowchart TD
A[Artificial intelligence] --> B[Rule-based systems and search]
    A --> C[Machine learning]
    C --> D[Deep learning]
```

| Concept | Meaning |
| --- | --- |
| AI | Broad field of systems performing tasks associated with intelligence. |
| Machine learning | Subset of AI that learns patterns from examples. |
| Deep learning | Subset of ML using multilayer neural networks. |
| Generative AI | Capability to generate text, images, audio or other content; many modern implementations use deep learning. |

## Architecture

```mermaid
flowchart TD
A[Email message] --> B[Convert to lowercase]
    B --> C{Contains configured phrase?}
    C -->|Yes| D[SPAM]
    C -->|No| E[NOT FLAGGED]
```

The function `is_spam(message)` checks for the exact substring `claim your prize` after converting the input to lowercase. It returns a Boolean. The main block prints a label for each example.

## Setup and run

Python is the only requirement. No external packages, API keys or paid services are needed.

```bash
git clone https://github.com/Techwithpraisejames/ai-from-scratch.git
cd ai-from-scratch/week-01-ai-fundamentals
python spam_rule.py
```

## Example results

These outputs follow directly from the three examples and deterministic rule in the script.

| Message | Output |
| --- | --- |
| Claim your prize today! | SPAM |
| Collect your reward today! | NOT FLAGGED |
| Your meeting is scheduled for tomorrow. | NOT FLAGGED |

The second message expresses a similar idea using different words, but the configured phrase is absent. Week 2 explores how a trained classifier can learn associations from labeled examples instead.

## Project files

| File | Purpose |
| --- | --- |
| [spam_rule.py](spam_rule.py) | Exact-phrase detection and three examples. |
| [exercises.md](exercises.md) | Practice and reflection tasks. |

## Next steps

Try adding another phrase, changing capitalization or testing legitimate messages that contain the configured phrase. This is an educational example, not a production spam filter.

## Continue learning

Next: [Week 2](../week-02-how-models-learn/README.md).

[Course website](https://ai-from-scratch-for-beginners.vercel.app/)
