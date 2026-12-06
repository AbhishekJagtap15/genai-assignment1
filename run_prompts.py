import os, json, re
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.environ["GROQ_API_KEY"])
MODEL = "openai/gpt-oss-120b"

PAIRS = ["pair1", "pair2", "pair3"]
CONFLICT_TYPES = ["contradictory_results", "methodological_disagreement",
                  "replication_failure", "definition_scope_mismatch",
                  "effect_size_disagreement", "outdated_information"]

SYSTEM = ("You are an expert research analyst. You compare two scientific papers and "
          "identify where their conclusions disagree. Answer only with valid JSON.")

def zero_shot(text_a, text_b):
    return f"""Below are excerpts from two scientific papers that study the same question.

=== PAPER A ===
{text_a}

=== PAPER B ===
{text_b}

Identify the main point on which the two papers disagree. Return a JSON object with exactly these keys:
- "conflicting_claim": one sentence stating the claim the papers disagree about
- "conflict_type": one of {CONFLICT_TYPES}
- "explanation": two to four sentences explaining the disagreement and its likely cause

Return only the JSON object."""

EXAMPLE = """Example of the expected reasoning and output.

=== PAPER A (example) ===
We propose a deep model for click prediction and show it outperforms logistic regression by 4% AUC on the Criteo dataset.

=== PAPER B (example) ===
We re-evaluate recent deep click-prediction models against carefully tuned logistic regression and gradient-boosted trees on Criteo. With proper tuning, the baselines match or exceed the deep models.

Structured comparison:
- Question both papers address: does the deep model beat classical baselines on Criteo?
- Paper A's finding: yes, +4% AUC.
- Paper B's finding: no, once baselines are tuned.
- Key difference in setup: strength of the baselines.

Output:
{"conflicting_claim": "The deep click-prediction model outperforms classical baselines on the Criteo dataset.",
 "conflict_type": "replication_failure",
 "explanation": "Paper A reports a 4% AUC gain over logistic regression. Paper B repeats the comparison with tuned logistic regression and gradient-boosted trees and finds no gain. The disagreement most likely comes from weak baselines in Paper A rather than from the deep model itself."}
"""

def few_shot_structured(text_a, text_b):
    return f"""{EXAMPLE}

Now do the same for the following two papers.

=== PAPER A ===
{text_a}

=== PAPER B ===
{text_b}

First write a short structured comparison (question, Paper A's finding, Paper B's finding, key difference in setup). Then output the JSON object with the keys "conflicting_claim", "conflict_type" (one of {CONFLICT_TYPES}) and "explanation" (two to four sentences). Put the JSON object last."""

STRATEGIES = {"zero_shot": zero_shot, "few_shot_structured": few_shot_structured}

def call(prompt):
    r = client.chat.completions.create(
        model=MODEL, temperature=0,
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": prompt}],
    )
    return r.choices[0].message.content

def extract_json(text):
    # take the last {...} block in the answer
    matches = re.findall(r"\{.*\}", text, flags=re.DOTALL)
    if not matches:
        return {"error": "no JSON found", "raw": text}
    try:
        return json.loads(matches[-1])
    except json.JSONDecodeError:
        return {"error": "invalid JSON", "raw": text}

def main():
    Path("outputs").mkdir(exist_ok=True)
    for pair in PAIRS:
        text_a = Path(f"papers/{pair}_a.txt").read_text()
        text_b = Path(f"papers/{pair}_b.txt").read_text()
        for name, build in STRATEGIES.items():
            raw = call(build(text_a, text_b))
            result = extract_json(raw)
            out = {"pair": pair, "strategy": name, "model": MODEL,
                   "result": result, "raw_response": raw}
            path = Path(f"outputs/{pair}_{name}.json")
            path.write_text(json.dumps(out, indent=2))
            print(f"{pair} / {name}: {result.get('conflict_type', result.get('error'))}")

if __name__ == "__main__":
    main()