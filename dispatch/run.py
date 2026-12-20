"""Batch scheduler for a single serial worker. All timestamps in seconds."""

import json, argparse, math
from pathlib import Path

data = json.loads(Path(__file__).with_name("trials.json").read_text())


def solve(jobs, slack=1.0, budget=None, price="tokens"):
    """Optimize projected correctness for a single serial worker with per-job deadlines."""
    if not jobs or not 1 <= slack <= 11 or (budget is not None and budget < 0):
        raise ValueError("Invalid jobs, reserve or token limit")
    if any(k not in data or not isinstance(t, int) or t < 0 for t, k in jobs):
        raise ValueError(
            "Each job needs nonnegative integer seconds and a known cohort"
        )
    states = {(0, 0): (0, [])}
    for deadline, name in sorted(jobs):
        nxt = {}
        for (elapsed, spent), (score, history) in states.items():
            for r in data[name]:
                if r["model"] != "tabpfn4":
                    continue
                end = elapsed + math.ceil(slack * r["seconds"])
                cost = r.get(price)
                if budget is not None and (
                    cost is None or not math.isfinite(cost) or cost < 0
                ):
                    raise ValueError("Budgeted scheduling needs a cost for every trial")
                total = spent + math.ceil(cost or 0)
                if end > deadline or (budget is not None and total > budget):
                    continue
                points = score + round(20000 * r["accuracy"])
                state = (end, total if budget is not None else 0)
                if state not in nxt or nxt[state][0] < points:
                    nxt[state] = (points, history + [(name, r["rows"], end, total)])
        states = nxt
        if not states:
            return None
    return max(states.values(), key=lambda v: (v[0], -v[1][-1][2], -v[1][-1][3]))


def plan(jobs, slack=1.0):
    answer = solve(jobs, slack)
    if answer is None:
        return None
    score, history = answer
    return score, [r[:3] for r in history]


def read_runs(path):
    records = [
        json.loads(line) for line in path.read_text().splitlines() if line.strip()
    ]
    if not records or len({(r["seed"], r["dataset"]) for r in records}) != 1:
        raise ValueError("Use one dataset and seed per file")
    if any(r["test_rows"] != 20000 or r["status"] != "ok" for r in records):
        raise ValueError("Expected complete runs on 20,000 held-out trips")
    if records[0]["model"] != "constant" or not any(
        r["model"] == "tabpfn4" for r in records
    ):
        raise ValueError("Start with the constant baseline and include TabPFN-4")
    return [
        dict(
            rows=r["train_rows"],
            model=r["model"],
            accuracy=r["accuracy"],
            balanced_accuracy=r["balanced_accuracy"],
            seconds=r["total_seconds"],
            tokens=r.get("estimated_cost", r.get("actual_cost_delta")),
            delta=r.get("actual_cost_delta"),
        )
        for r in records
    ]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--seconds", type=int, default=130)
    a.add_argument("--reserve", type=float, default=0.2)
    a.add_argument("--jobs", type=Path, help="JSON array of [deadline, cohort] pairs")
    a.add_argument("--week", type=Path)
    a.add_argument("--month", type=Path)
    a.add_argument("--tokens", type=int, help="Maximum planned token use")
    a.add_argument("--meter", choices=["tokens", "delta"], default="tokens")
    a.add_argument("--json", action="store_true", help="Machine-readable plan")
    opt = a.parse_args()
    for cohort, path in [("week", opt.week), ("month", opt.month)]:
        if path:
            data[cohort] = read_runs(path)
    jobs = (
        json.loads(opt.jobs.read_text())
        if opt.jobs
        else [(opt.seconds, c) for c in ["week", "month", "month", "month"]]
    )
    if not jobs or not 0 <= opt.reserve <= 10:
        a.error("Need jobs and 0 to 10 reserve")
    try:
        best = solve(jobs, 1 + opt.reserve, opt.tokens, opt.meter)
    except ValueError as error:
        a.error(str(error))
    if opt.json:
        print(
            json.dumps(
                dict(
                    feasible=bool(best),
                    projected_correct=best[0] if best else None,
                    meter=opt.meter,
                    jobs=[
                        dict(cohort=k, rows=r, finish_s=t, cumulative_tokens=v)
                        for k, r, t, v in best[1]
                    ]
                    if best
                    else [],
                )
            )
        )
        raise SystemExit(0 if best else 1)
    if best is None:
        raise SystemExit("No plan fits. Split the queue or extend the deadline.")
    print("Expected correct (proxy)", best[0])
    for cohort, size, end, spent in best[1]:
        print(cohort, size, "finish by", end, "cumulative tokens", spent)
    for mode in ["smallest", "largest"]:
        rows = [
            sorted(
                (r for r in data[c] if r["model"] == "tabpfn4"), key=lambda r: r["rows"]
            )[0 if mode == "smallest" else -1]
            for _, c in sorted(jobs)
        ]
        print(
            mode,
            "seconds",
            sum(math.ceil((1 + opt.reserve) * r["seconds"]) for r in rows),
            "score",
            sum(round(20000 * r["accuracy"]) for r in rows),
        )
