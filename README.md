# Assignment 1: Detecting Scientific Conflicts with Prompting

Engineering with Generative AI, Winter Semester 2026/27, RPTU Kaiserslautern-Landau.
Author: Abhishek Jagtap.

The script gives a language model the abstracts of two papers that disagree, asks it to
identify the conflict, and writes the answer as JSON. Two prompting strategies are run on
three paper pairs and compared against hand-written gold labels.

## Repository layout

```
gold/            gold-label JSON files, one per pair (jagtap-pair1.json ...)
papers/          abstracts used as model input (pairN_a.txt, pairN_b.txt)
outputs/         model answers, one JSON per pair and strategy
fetch_abstracts.py   downloads the six abstracts from the arXiv API into papers/
run_prompts.py       runs both prompting strategies on all pairs and writes outputs/
requirements.txt
```

## Paper pairs

| Pair | Paper A | Paper B |
|---|---|---|
| 1 | He et al. 2017, Neural Collaborative Filtering (arXiv:1708.05031) | Rendle et al. 2020, Neural Collaborative Filtering vs. Matrix Factorization Revisited (arXiv:2005.09683) |
| 2 | Zhou et al. 2021, Informer (arXiv:2012.07436) | Zeng et al. 2023, Are Transformers Effective for Time Series Forecasting? (arXiv:2205.13504) |
| 3 | Wei et al. 2022, Emergent Abilities of Large Language Models (arXiv:2206.07682) | Schaeffer et al. 2023, Are Emergent Abilities of LLMs a Mirage? (arXiv:2304.15004) |

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a file `.env` in the repository root containing your Groq API key:

```
GROQ_API_KEY=gsk_...
```

Then:

```bash
python fetch_abstracts.py   # writes papers/*.txt (already included, re-run to refresh)
python run_prompts.py       # writes outputs/pairN_<strategy>.json
```

Model: `openai/gpt-oss-120b` via the Groq API, temperature 0. Change the `MODEL`
constant in `run_prompts.py` to use another model.

## Prompting strategies

* `zero_shot`: a direct instruction with the two texts and the required JSON schema.
* `few_shot_structured`: the same instruction preceded by one worked example, and a
  request to write a short structured comparison (question, finding A, finding B, key
  difference in setup) before the JSON.

Both strategies receive identical paper text. Each output file stores the parsed JSON
and the raw model response.

## AI tools

Claude (Anthropic) was used to draft the code skeleton, the gold-label JSON files and the
report structure. All gold labels were checked against the papers by the author.
