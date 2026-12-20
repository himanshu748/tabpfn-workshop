# Context dispatch

**Four prediction jobs. One deadline.** A 130-second window fits three 500k jobs and one 100k job. That buys 335 additional expected correct calls over the smallest contexts and finishes in 115 modeled seconds. Full contexts need 423 seconds.

**[▶ Watch and try the interactive replay](https://himanshu748.github.io/tabpfn-workshop/dispatch/)** · [Download MP4](https://raw.githubusercontent.com/himanshu748/tabpfn-workshop/main/dispatch/demo.mp4) · [Actual terminal output](transcript.txt) · [Code](run.py)

## [How much runtime uncertainty can the queue absorb?](study.md)

At 130 seconds, increasing the reserve from 20% to 50% costs 29 projected correct answers. The scheduler matched exhaustive search in all 24 scenarios.

[Reproduce the comparison](../STUDIES.md)

![Results](result.png)

## A second constraint changes the answer

A deadline alone can produce an unaffordable plan. With 130 seconds and a 20% time reserve, the best measured plan changes as follows.

| Token limit | Planned use | Finish (s) | Projected correct / 80,000 |
|---:|---:|---:|---:|
| 100,000 | 83,900 | 26 | 60,198 |
| 500,000 | 179,500 | 40 | 60,390 |
| 1,000,000 | 685,454 | 65 | 60,419 |
| 2,000,000 | 1,697,362 | 115 | 60,477 |

The 25k month run shows a 12,000 token estimate but an account change of 259,200. The logs cannot attribute that difference to a particular cause. By default the planner uses estimates where available and falls back to recorded deltas for the week. With `--meter delta`, the entire 100k plan becomes infeasible. Neither mode guarantees a bill.

```sh
python run.py --seconds 130 --tokens 100000 --json
python run.py --seconds 130 --tokens 100000 --meter delta --json
python test_budget.py
```

The second command returns exit code 1 and a JSON result with an empty schedule. This lets a pipeline defer an infeasible batch. The planner never contacts the prediction service. The exhaustive test checks 192 combinations of time limits, reserves, cost assumptions and token limits against all 192 candidate schedules per combination.

## How it works

Feed --jobs a JSON array of [deadline_seconds, cohort] pairs. All jobs arrive together. The dynamic program considers each measured TabPFN context, rounds reserved seconds up, and keeps the best accuracy sum per elapsed second and cumulative token count when capped. Default reserve is 20%. The queue is hypothetical. Mixing reference machines and repeating a cohort gives planning proxies, not measured production throughput.

## Run locally

From this directory with Python 3.12, run the following commands.


```bash
python run.py
python run.py --seconds 60
```

## Evidence and reproduction

This project uses **existing model runs** from [tabpfn4-scale-atlas](https://github.com/himanshu748/tabpfn4-scale-atlas). The new contribution is the analysis or decision logic above. No fresh inference is implied. The linked repository contains the model pipeline and data preparation steps. Fresh hosted runs consume allowance. The default demo uses only the Python standard library.

The target is a tip of at least 20% on card-paid NYC Yellow Taxi rides. First week uses January 1–6, 2024 to predict January 7. Month uses January 1–24 to predict January 25–31. Each test sample has 20,000 rides. The cohorts overlap and cannot be pooled as independent tests. Runtime includes fitting and prediction. Hardware describes the client runner, not the remote model server.

| Window | Model | Rows | Accuracy | Seconds | CPUs / GB |
|---|---|---:|---:|---:|---:|
| week | lightgbm | 25,000 | 0.71285 | 0.59 | 8 / 33.6 |
| week | tabpfn4 | 25,000 | 0.74600 | 6.61 | 8 / 33.6 |
| week | lightgbm | 100,000 | 0.73705 | 0.96 | 8 / 33.6 |
| week | tabpfn4 | 100,000 | 0.75000 | 12.96 | 8 / 33.6 |
| week | lightgbm | 399,656 | 0.74490 | 2.65 | 8 / 33.6 |
| week | tabpfn4 | 399,656 | 0.75130 | 49.31 | 8 / 33.6 |
| month | lightgbm | 25,000 | 0.72600 | 0.74 | 4 / 16.8 |
| month | tabpfn4 | 25,000 | 0.75370 | 3.89 | 4 / 16.8 |
| month | lightgbm | 100,000 | 0.74690 | 1.56 | 4 / 16.8 |
| month | tabpfn4 | 100,000 | 0.75650 | 5.98 | 4 / 16.8 |
| month | lightgbm | 500,000 | 0.75540 | 5.35 | 4 / 16.8 |
| month | tabpfn4 | 500,000 | 0.75795 | 27.03 | 4 / 16.8 |
| month | lightgbm | 1,736,579 | 0.75545 | 18.52 | 4 / 16.8 |
| month | tabpfn4 | 1,736,579 | 0.75955 | 100.79 | 4 / 16.8 |

[Week records](https://github.com/himanshu748/tabpfn4-scale-atlas/blob/main/results/scale_week.jsonl) · [Month records](https://github.com/himanshu748/tabpfn4-scale-atlas/blob/main/results/scale_month.jsonl). Follow the linked Reproduce section to rerun the benchmarks. trials.json retains the fields needed for the offline calculation.

[Apache 2.0](../LICENSE) covers the project code. Upstream data and models keep their own terms.

## Verify against the source experiment

From this project directory, check out the exact upstream revision and use its outputs directly. For new model calls, follow the [upstream instructions](https://github.com/himanshu748/tabpfn4-scale-atlas/tree/e8ddcca23007e7bc243a5bdce092a863c4726c31).

```bash
SRC=$(mktemp -d)
git clone https://github.com/himanshu748/tabpfn4-scale-atlas.git "$SRC"
git -C "$SRC" checkout --detach e8ddcca23007e7bc243a5bdce092a863c4726c31
python run.py --week "$SRC/results/scale_week.jsonl" --month "$SRC/results/scale_month.jsonl"
```
