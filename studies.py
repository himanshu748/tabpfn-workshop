"""Rebuild all project evidence tables using only the Python standard library."""

import csv
import itertools
import json
import math
import random
import runpy
from pathlib import Path
from statistics import mean, NormalDist

ROOT = Path(__file__).resolve().parent
studies = {}


def read(path):
    return json.loads((ROOT / path).read_text())


def code(key):
    return runpy.run_path(str(ROOT / key / "run.py"))


def report(key, title, columns, rows, note):
    assert key not in studies and rows and all(len(row) == len(columns) for row in rows)
    studies[key] = dict(title=title, columns=columns, rows=rows, note=note)


def scale():
    runs = read("missed/trials.json")
    atlas = []
    costs = []
    for cohort, records in runs.items():
        subset = [r for r in records if r["model"] == "tabpfn4"]
        full = subset[-1]
        n = round(records[0]["accuracy"] * 20000)
        for r in subset[:-1]:
            gain = round((full["accuracy"] - r["accuracy"]) * 20000)
            seconds = full["seconds"] - r["seconds"]
            atlas.append(
                [
                    cohort,
                    f"{r['rows']:,}",
                    gain,
                    round(seconds, 2),
                    round(seconds / gain, 2) if gain > 0 else "—",
                ]
            )
        for ratio in [0.25, 0.5, 1, 2, 5]:

            def loss(r):
                fn, fp = code_counts(r, 20000 - n, n)
                return fn * ratio + fp

            # Include trivial all-negative and all-positive decisions.
            contenders = [
                (loss(r), r["model"] + " " + f"{r['rows']:,}")
                for r in records
                if r["model"] != "constant"
            ]
            contenders.extend(
                [((20000 - n) * ratio, "always negative"), (n, "always positive")]
            )
            best, name = min(contenders)
            costs.append(
                [cohort, ratio, name, round(best, 2), round(loss(full) - best, 2)]
            )
    report(
        "atlas",
        "What did the last rows buy?",
        ["Window", "Sample", "Extra correct", "Extra sec", "Sec per net gain"],
        atlas,
        "Each row compares a sample to the full window on the same 20,000 later trips. The last column divides added wall time by net additional correct answers. Timings are single runs on different hardware across windows.",
    )
    report(
        "missed",
        "When should you skip the model?",
        ["Window", "Miss cost", "Lowest loss", "Loss", "Full model regret"],
        costs,
        "Each false alarm costs one unit. Regret measures how much more the full TabPFN-4 run costs than the best listed option. Simple constant actions can win at extreme prices. These are retrospective choices at fixed thresholds.",
    )
    plan = code("dispatch")["plan"]
    table = []
    for deadline in [20, 40, 60, 90, 130, 200, 300, 430]:
        row = [deadline]
        for factor in [1, 1.2, 1.5]:
            jobs = [(deadline, k) for k in ["month"] * 3 + ["week"]]
            best = plan(jobs, factor)
            # Check the dynamic program against the complete Cartesian product.
            options = [[r for r in runs[k] if r["model"] == "tabpfn4"] for _, k in jobs]
            brute = max(
                (
                    sum(round(r["accuracy"] * 20000) for r in combo)
                    for combo in itertools.product(*options)
                    if sum(math.ceil(factor * r["seconds"]) for r in combo) <= deadline
                ),
                default=None,
            )
            assert (best[0] if best else None) == brute
            row.append(f"{brute:,}" if brute else "No fit")
        table.append(row)
    report(
        "dispatch",
        "How much runtime uncertainty can the queue absorb?",
        ["Deadline (s)", "No reserve", "20% reserve", "50% reserve"],
        table,
        "Each cell is projected correct answers across four serial jobs. All 192 context combinations were checked for each of 24 scenarios. Reserve inflates every runtime before rounding up. This simulates repeated jobs using fixed measurements.",
    )


code_counts = code("missed")["counts"]


def churn():
    rates = code("serve")["rates"]
    trials = [r for r in read("serve/session.json") if r["status"] == "ok"]
    counts = []
    for r in trials:
        ((pos, tpr, fpr),) = rates(r)
        tp = round(tpr * pos)
        fp = round(fpr * (600 - pos))
        counts.append((r["name"], tp, fp, tpr, fpr))
    base = counts[0]
    report(
        "arena",
        "What changed behind the leaderboard?",
        ["Trial", "Caught", "False calls", "Extra caught", "Extra false calls"],
        [[name, tp, fp, tp - base[1], fp - base[2]] for name, tp, fp, _, _ in counts],
        "The same 600 validation cases drove model selection. Counts are reconstructed from full-precision scores assuming churn is the minority class. This historical session predates the training-only frequency fix.",
    )
    gate = []
    for trial in trials[1:]:
        lift = trial["balanced_accuracy"] - trials[0]["balanced_accuracy"]
        auc = trial["roc_auc"] - trials[0]["roc_auc"]
        slack = 8 - trial["seconds"]
        gate.append(
            [
                trial["name"],
                round((lift - 0.06) * 100, 4),
                round((auc + 0.001) * 100, 4),
                round(slack, 2),
                "Retest" if lift >= 0.06 and auc >= -0.001 and slack >= 0 else "Block",
            ]
        )
    report(
        "gate",
        "How close was each trial to rejection?",
        ["Trial", "Gain margin (pp)", "AUC margin (pp)", "Time left (s)", "Gate"],
        gate,
        "Negative values fail the check. A 6 percentage point gain, at most 0.1 point AUC loss and an 8 second cap must all hold. The rejected 12-estimator run has no scores. A passing result still requires a new test set.",
    )
    table = []
    for limit in [250, 300, 350, 400, 450, 500, 550]:

        def robust(lo, hi):
            scores = []
            for name, _, _, tpr, fpr in counts:
                peak = max((q * tpr + (1 - q) * fpr) * 1000 for q in [lo, hi])
                if peak <= limit:
                    scores.append((tpr, -peak, name))
            return max(scores)[2] if scores else "Abstain"

        table.append(
            [limit, robust(0.26, 0.26), robust(0.21, 0.31), robust(0.16, 0.36)]
        )
    report(
        "serve",
        "Which call plan survives a prevalence shift?",
        ["Calls per 1,000", "26% churn", "21–31% churn", "16–36% churn"],
        table,
        "Choose the highest recall among policies that fit at both endpoints. Expected calls are linear in prevalence if conditional rates stay fixed. Actual daily volume can still exceed its expectation. The analysis uses the recorded Arena session.",
    )


def thinking():
    data = list(csv.DictReader((ROOT / "guard/bench.csv").open()))
    budget = []
    pairing = []
    guard = []
    for off in data:
        if off["mode"] != "off":
            continue
        name = off["dataset"]
        n = int(off["test_rows"])
        for alt in data:
            if alt["dataset"] != name or alt["mode"] == "off":
                continue
            time = float(alt["total_seconds"]) - float(off["total_seconds"])
            tokens = int(
                float(alt["cost_for_comparison"]) - float(off["cost_for_comparison"])
            )
            gain, damage = code("guard")["tolerates"](off, alt, 5.01)
            guard.append(
                [
                    name,
                    alt["mode"],
                    round(gain, 3),
                    max(0, math.ceil(gain / damage) - 1),
                    round(gain - 2 * damage, 3),
                    round(gain - 5 * damage, 3),
                ]
            )
            if not off["accuracy"]:
                budget.append(
                    [name, alt["mode"], round(time, 1), f"{tokens:,}", "RMSE only"]
                )
                continue
            budget.append(
                [
                    name,
                    alt["mode"],
                    round(time, 1),
                    f"{tokens:,}",
                    f"{tokens / gain:,.0f}",
                ]
            )
            a, b = [round(n * float(r["accuracy"])) for r in [off, alt]]
            assert b > a
            for threshold in [0.05, 0.025, 0.01]:
                last = None
                for losses in range(n - b + 1):
                    d = 2 * losses + b - a
                    p = min(
                        1, 2 * sum(math.comb(d, i) for i in range(losses + 1)) / 2**d
                    )
                    if p >= threshold:
                        break
                    last = losses
                pairing.append(
                    [
                        name,
                        threshold,
                        b - a,
                        last if last is not None else "None",
                        losses,
                        round(p, 5),
                    ]
                )
    report(
        "compass",
        "What does each additional correct prediction cost?",
        ["Dataset", "Mode", "Extra sec", "Extra tokens", "Tokens per net gain"],
        budget,
        "Compare each mode to off using the adjusted cost column. Adult gained three correct classifications but lost balanced accuracy. Housing predicts a continuous value, so it has no correct-count denominator.",
    )
    report(
        "uncertainty",
        "How few reversals would change the conclusion?",
        [
            "Dataset",
            "Cutoff",
            "Net gain",
            "Last passing losses",
            "First failing losses",
            "Exact p",
        ],
        pairing,
        "Losses are examples that off gets right and medium gets wrong. The reported p is the two-sided exact sign test at the first failing overlap. Paired predictions were not recorded, so these are sensitivity limits.",
    )
    report(
        "guard",
        "How much of the gain survives an audit?",
        ["Dataset", "Mode", "Initial gain", "Safe edits", "Floor at 2", "Floor at 5"],
        guard,
        "Classification gains count correct answers. Housing gains are reductions in summed squared error assuming labels and predictions in [0, 5.01]. A nonpositive floor leaves the outcome uncertain. It does not establish that Thinking loses.",
    )


def agents():
    checks = read("agent/checks.json")
    agent = []
    for label, r in checks.items():
        agent.append(
            [
                label,
                r["questions"],
                r["route_correct"],
                f"{r['prediction_target_correct']}/{r['prediction_questions']}",
                f"{r['lookup_answer_correct']}/{r['lookup_questions']}",
            ]
        )
    report(
        "agent",
        "Did the route lead to the right answer?",
        ["Question set", "Cases", "Routes", "Targets", "Lookup answers"],
        agent,
        "The transfer set is shown before and after repairs. These tests measure the fallback router. All three sets informed development. Forecast target checks do not evaluate prediction accuracy.",
    )
    for folder in ["parts", "orchard"]:
        table = []
        items = {
            r["id"]: r for r in csv.DictReader((ROOT / folder / "example.csv").open())
        }
        repeats = read(folder + "/validation.json")
        assert len(repeats) == 5
        for seed, folds in repeats.items():
            assert len(folds) == 5 and len(set().union(*folds)) == 200
            scores = [0, 0, 0, 0]
            for fold in folds:
                assert len(fold) == 40 and all(0 <= p <= 1 for p in fold.values())
                # Within-fold batches make sure no selected label entered a competing fit.
                for start in range(0, 40, 10):
                    batch = list(fold)[start : start + 10]
                    ranked = sorted(batch, key=fold.get, reverse=True)
                    if folder == "parts":

                        def pack(values):
                            states = {0: (0, [])}
                            for part in batch:
                                cost = int(items[part]["cost"])
                                for spent, (gain, ids) in list(states.items()):
                                    proposed = spent + cost
                                    value = gain + values[part] * int(
                                        items[part]["downtime"]
                                    )
                                    if (
                                        proposed <= 8
                                        and value > states.get(proposed, (-1,))[0]
                                    ):
                                        states[proposed] = (value, ids + [part])
                            return max(states.values(), key=lambda pair: pair[0])[1]

                        greedy = []
                        left = 8
                        for part in ranked:
                            price = int(items[part]["cost"])
                            if price <= left:
                                greedy.append(part)
                                left -= price
                        # Reveal actual failures only for scoring and the hindsight ceiling.
                        picks = pack(fold)
                        naive = pack(dict.fromkeys(batch, 1))
                        labels = {k: int(items[k]["failed"]) for k in batch}
                        for i, plan in enumerate([picks, greedy, naive, pack(labels)]):
                            assert sum(int(items[k]["cost"]) for k in plan) <= 8
                            scores[i] += sum(
                                labels[k] * int(items[k]["downtime"]) for k in plan
                            )
                    else:

                        def coverage(plan):
                            return len({items[k]["zone"] for k in plan})

                        first = {}
                        for k in ranked:
                            first.setdefault(items[k]["zone"], k)
                        picks = (
                            list(first.values())
                            + [k for k in ranked if k not in first.values()]
                        )[:4]
                        for i, plan in enumerate([picks, ranked[:4]]):
                            scores[i] += sum(int(items[k]["spoiled"]) for k in plan)
                            scores[i + 2] += coverage(plan)
            if folder == "parts":
                assert max(scores[:3]) <= scores[3]
            else:
                assert scores[2] >= scores[3]
            table.append([seed, *scores])
        table.append(
            ["Mean", *[round(mean(row[j] for row in table), 1) for j in range(1, 5)]]
        )
        if folder == "parts":
            report(
                folder,
                "Did the spares cover actual failures?",
                ["Seed", "Optimized", "Risk first", "Hours only", "Hindsight"],
                table,
                "Simulated downtime hours covered across twenty ten-part batches per seed, eight budget units each. Risk first buys the highest affordable risks. Hours only ignores probability. Hindsight sees the outcomes. Every prediction comes from a held-out fold of local TabPFN v1. The same 200 synthetic rows recur across seeds.",
            )
        else:
            report(
                folder,
                "How much spoilage does wider coverage miss?",
                ["Seed", "Zone hits", "Risk hits", "Zone visits", "Risk visits"],
                table,
                "Each policy gets four inspections per batch. Hits count spoiled lots found. Visits sum distinct zones per batch across twenty batches. Local TabPFN v1 scored each batch out of fold. All five seeds reuse the same 200 synthetic rows.",
            )


def relations():
    views = code("schema")["views"]
    ref = views["events"]
    report(
        "nested",
        "Which relationships actually help?",
        ["View", "AP", "Δ AP (pp)", "ROC AUC", "Δ AUC (pp)"],
        [
            [
                name,
                ap,
                round(100 * (ap - ref[1]), 2),
                auc,
                round(100 * (auc - ref[2]), 2),
            ]
            for name, (_, ap, auc) in views.items()
        ],
        "Differences use the events-only view as the reference. Adding parent text to the nested view lowered both scores. This is one time anchor, so the comparison does not establish stability over time.",
    )
    schema = code("schema")
    example = read("schema/event.jsonl")
    data = []
    for name, (flags, ap, _) in views.items():
        out = schema["project"](example, name)
        children = out.pop("commits", [])
        assert all(c["event_id"] == out["id"] for c in children)
        assert all("message" not in c and "title" not in c for c in children)
        assert ("title_length" in out) == ("parent_text" in flags)
        assert all(("length" in c) == ("child_text" in flags) for c in children)
        data.append(
            [
                name,
                len(out),
                len(children),
                sum("length" in c for c in children) + int("title_length" in out),
                round(100 * (views["nested"][1] - ap), 2),
            ]
        )
    report(
        "schema",
        "What survives each projection?",
        ["View", "Parent fields", "Child links", "Text lengths", "AP gap (pp)"],
        data,
        "The field and link counts come from the supplied example event. AP gaps use the separate GH Archive experiment relative to the nested model. The sample projection keeps no raw message or title. Lengths may still reveal information.",
    )
    queue = code("triage")
    policies = []
    for name, (accuracy, f1, ap) in queue["runs"].items():
        ((tp, fp, fn),) = queue["feasible"](accuracy, f1)
        policies.append((name, tp + fp, fp, fn))
    table = []
    for limit in [300, 302, 332, 357, 400]:
        row = [limit]
        for ratio in [1, 2, 3, 5, 10]:
            costs = [
                (fp + ratio * fn, name) for name, c, fp, fn in policies if c <= limit
            ]
            row.append(min(costs)[1] if costs else "No fit")
        table.append(row)
    report(
        "triage",
        "When does the ranking winner lose the queue?",
        ["Capacity", "1× miss", "2×", "3×", "5×", "10×"],
        table,
        "One false alarm costs one unit. Use the column for the relative cost of missing a push. A higher AP can coexist with lower recall at the recorded threshold. These are fixed thresholds, with no retuning.",
    )


def robots():
    timeline = []
    inspection = []
    crew = []
    inspect = code("inspection")["sort"]
    dispatch = code("crew")["dispatch"]
    for scenario in ["drift", "mixed"]:
        d = read("crew/" + scenario + ".json")
        assert d == read("inspection/" + scenario + ".json")
        assert all(len(row) == 6 for rows in d.values() for row in rows)
        for source in ["TabPFN", "rule"]:
            first = [
                (t, d[source][i][j])
                for i, r in enumerate(d["truth"])
                for j, t in enumerate(r)
                if t is not None
            ]
            timeline.append(
                [
                    scenario,
                    source,
                    len(first),
                    *[
                        sum(a is not None and a <= t + lag for t, a in first)
                        for lag in (0, 10, 20, 40)
                    ],
                ]
            )
        for delay in [0, 8, 16, 32]:
            model = inspect(d, "TabPFN", 12, delay)
            rule = inspect(d, "rule", 12, delay)
            assert model[0] + model[2] == rule[0] + rule[2]
            inspection.append(
                [
                    scenario,
                    delay,
                    model[0],
                    rule[0],
                    model[1] - rule[1],
                    model[0] - rule[0],
                ]
            )
        # Pair each detector on exactly the same random layout of stations.
        rng = random.Random(17)
        for fleet in [1, 2, 4, 8]:
            differences = []
            for _ in range(200):
                order = list(range(len(d["truth"])))
                rng.shuffle(order)
                layout = {k: [rows[i] for i in order] for k, rows in d.items()}
                differences.append(
                    dispatch(layout, "rule", fleet, 1, 10)[0]
                    - dispatch(layout, "TabPFN", fleet, 1, 10)[0]
                )
            differences.sort()
            crew.append(
                [
                    scenario,
                    fleet,
                    sum(x > 0 for x in differences),
                    round(mean(differences), 1),
                    round(differences[9], 1),
                    round(differences[189], 1),
                ]
            )
    report(
        "tabby",
        "When did the first warning arrive?",
        ["Faults", "Detector", "Joints", "By onset", "+1 s", "+2 s", "+4 s"],
        timeline,
        "Each column counts faulty joints flagged by that deadline, including early flags. This uses first warnings. The recorded failover controller waits for two consecutive signals. Early flags alone are not proof of better placement.",
    )
    report(
        "inspection",
        "Does a late warning still help?",
        [
            "Scenario",
            "Lag (ticks)",
            "Model hits",
            "Rule hits",
            "Extra checks on safe parcels",
            "Extra hits",
        ],
        inspection,
        "Twelve lanes and eight rounds with the same fault timeline. A tick lasts 0.1 simulated seconds. Only the availability of the signal is delayed. This fixed replay cannot measure how inspections might change later faults.",
    )
    report(
        "crew",
        "Does the result depend on station order?",
        ["Scenario", "Carts", "Wins / 200", "Mean saved (s)", "5th pct", "95th pct"],
        crew,
        "Each detector faced the same 200 shuffled layouts per setting. Positive values are simulated joint-fault seconds saved by TabPFN. Percentiles describe layout sensitivity on fixed recordings. They are not confidence intervals for real factories.",
    )


def generate():
    studies.clear()
    scale()
    churn()
    thinking()
    agents()
    relations()
    robots()
    assert len(studies) == 18
    return studies


if __name__ == "__main__":
    for key, item in generate().items():
        path = ROOT / key / "study.md"
        md = [
            "# " + item["title"],
            "",
            item["note"],
            "",
            "| " + " | ".join(item["columns"]) + " |",
            "|" + "---|" * len(item["columns"]),
        ]
        md += ["| " + " | ".join(map(str, row)) + " |" for row in item["rows"]]
        md += [
            "",
            "[Try the interactive demo](https://himanshu748.github.io/tabpfn-workshop/"
            + key
            + "/) · [Reproduce the comparison](../STUDIES.md)",
        ]
        path.write_text("\n".join(md) + "\n")
        print(key, item["rows"][-1])
