"""Small CSV agent. A local language model routes questions. TabPFN scores new rows."""

import argparse, csv
import numpy as np

domain = "spare part failures"
features = ["wear", "hours", "vibration"]
target = "failed"


def decide(rows, probs, budget):
    options = {0: (0, [])}
    for r, p in zip(rows, probs):
        cost = int(r["cost"])
        if cost <= 0:
            raise ValueError("Cost must be positive")
        for spent, (value, items) in list(options.items()):
            new = spent + cost
            gain = value + p * float(r["downtime"])
            if new <= budget and gain > options.get(new, (-1,))[0]:
                options[new] = (gain, items + [r["id"]])
    spent, (best, items) = max(options.items(), key=lambda item: item[1][0])
    greedy = 0
    left = budget
    for row, risk in sorted(zip(rows, probs), key=lambda pair: -pair[1]):
        if int(row["cost"]) <= left:
            left -= int(row["cost"])
            greedy += float(risk) * float(row["downtime"])
    print(
        f"Expected hours gained versus buying highest risks first: {best - greedy:.2f}"
    )
    print(
        "Stock", items, "cost", spent, "expected hours covered", round(float(best), 2)
    )


def route(question):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    name = "Qwen/Qwen2.5-0.5B-Instruct"
    tok = AutoTokenizer.from_pretrained(name)
    llm = AutoModelForCausalLM.from_pretrained(
        name, use_safetensors=True, torch_dtype=torch.bfloat16
    )
    prompt = f"""Classify a question about {domain}. Answer A for a forecast on unseen rows, B for a fact about known rows.
Will a new batch fail? A
How many failures were recorded? B
Which items are likely to fail? A
What was the historical failure rate? B
{question}"""
    ids = tok.apply_chat_template(
        [{"role": "user", "content": prompt}],
        add_generation_prompt=True,
        return_tensors="pt",
    )
    with torch.no_grad():
        scores = (
            llm(ids)
            .logits[
                0, -1, [tok.encode(x, add_special_tokens=False)[0] for x in ("A", "B")]
            ]
            .softmax(0)
        )
    return float(scores[0])


def ask(file, question, budget):
    with open(file) as stream:
        rows = list(csv.DictReader(stream))
    if not rows or len(rows) > 1000:
        raise ValueError("Need between 1 and 1000 rows")
    required = set(features + [target, "id"]) | (
        {"cost", "downtime"} if target == "failed" else {"zone"}
    )
    if not required <= set(rows[0]):
        raise ValueError(
            "Missing columns: " + ", ".join(sorted(required - set(rows[0])))
        )
    ids = [(r["id"] or "").strip() for r in rows]
    if not all(ids) or len(ids) != len(set(ids)):
        raise ValueError("Use unique, nonempty row IDs")
    known = [r for r in rows if r[target] != ""]
    new = [r for r in rows if r[target] == ""]
    if {r[target] for r in known} != {"0", "1"}:
        raise ValueError("Need both 0 and 1 in history")
    print(question)
    q = question.lower()
    past = any(w in q for w in ("historical", "recorded", "previous", "past "))
    future = any(w in q for w in ("likely", "forecast", "will ", "predict", "future"))
    if past and future:
        return print("Please separate the historical and forecast questions.")
    if past and any(w in q for w in ("how many", "count", "rate", "fraction")):
        y = sum(int(r[target]) for r in known)
        print(
            f"Historical count | {y}/{len(known)} positive rows ({y / len(known):.1%})"
        )
        return
    if future and not new:
        raise ValueError("Leave future targets blank")
    if len(known) < 10:
        raise ValueError("At least ten labelled rows are needed for a forecast")
    for r in new:
        if target == "failed":
            hours = float(r["downtime"])
            if int(r["cost"]) <= 0 or not np.isfinite(hours) or hours < 0:
                raise ValueError(
                    "Use positive integer costs and finite, nonnegative downtime"
                )
        elif not (r["zone"] or "").strip():
            raise ValueError("Each new lot needs an inspection zone")
    prob = route(question)
    print(f"Qwen forecast preference {prob:.3f} | target {target}")
    if abs(prob - 0.5) < 0.05:
        return print("Please specify historical count or forecast.")
    if prob < 0.5 and future:
        return print("Forecast wording conflicts with the router. Please rephrase.")
    if prob < 0.5:
        y = sum(int(r[target]) for r in known)
        print(f"Lookup | {y}/{len(known)} positive history rows ({y / len(known):.1%})")
        return
    if not new:
        raise ValueError("Leave future targets blank")

    def X(rs):
        x = np.array([[float(r[k]) for k in features] for r in rs])
        if not np.isfinite(x).all():
            raise ValueError("Missing or infinite predictors")
        return x

    from tabpfn import TabPFNClassifier

    m = TabPFNClassifier(device="cpu", N_ensemble_configurations=3, seed=17)
    m.fit(X(known), np.array([int(r[target]) for r in known]))
    p = m.predict_proba(X(new))[:, 1]
    print(f"TabPFN | {len(known)} labelled rows, {len(new)} open cases")
    print(
        "Highest risks",
        ", ".join(f"{new[i]['id']} {p[i]:.3f}" for i in np.argsort(-p)[:3]),
    )
    print("Scores estimate risk from the labelled rows. They are not guarantees.")
    decide(new, p, budget)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("question")
    p.add_argument("--budget", type=int, default=8)
    opt = p.parse_args()
    if not 0 <= opt.budget <= 1000:
        p.error("invalid budget")
    ask(opt.csv, opt.question, opt.budget)
