# Spare shelf

**Which spares earn their shelf space?** TabPFN scores ten open parts. The eight-unit budget buys L200, L204 and L205 for 9.9 expected hours of downtime covered. L209 has high risk but misses the cut.

**[▶ Watch and try the interactive replay](https://himanshu748.github.io/tabpfn-workshop/parts/)** · [Download MP4](https://raw.githubusercontent.com/himanshu748/tabpfn-workshop/main/parts/demo.mp4) · [Actual terminal output](transcript.txt) · [Code](run.py)

## [Did the spares cover actual failures?](study.md)

The optimized policy beat risk-first buying on all five splits, averaging 23.2 extra simulated hours covered per 200 labelled parts.

[Reproduce the comparison](../STUDIES.md)

![Results](result.png)

## Out-of-fold check

On 200 synthetic rows, five-fold validation gave 0.9883 ROC AUC and 0.0428 Brier score against a 0.1949 prevalence baseline. Lower Brier is better. The ten open cases have unknown outcomes. These results only describe the synthetic generator.

[Per-row predictions](scores.json) · [Reproduce the evaluation](../LABS.md)

## How it works

The historical route counts recorded failures. For a forecast, Qwen routes to a local TabPFN model on wear, hours and vibration. A knapsack solver maximizes predicted downtime covered within the parts budget.

## Run locally

From this directory with Python 3.12, run the following commands.

Install into a fresh virtual environment. On Linux CPU, install the CPU build of PyTorch first. The first prediction downloads public Qwen2.5-0.5B-Instruct and TabPFN v1 weights. No API key is needed. Only load trusted checkpoints.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python run.py example.csv "How many parts failed in the historical data?" --budget 8
python run.py example.csv "Which new parts are likely to fail?" --budget 8
```

The supplied CSV contains 200 synthetic labelled examples and 10 future cases with blank targets. Use the same schema for another file, with numeric inputs and 0/1 outcomes. The target is fixed by the domain. The maximum file size is 1,000 rows. The agent supports historical positive counts and forecasts, not general spreadsheet questions. Explicit history counts bypass the model. Ambiguous mixed-time questions request clarification. Otherwise the local language model compares the A and B tokens, which can misroute unfamiliar phrasing. Only predictor columns reach TabPFN. Scores are uncalibrated and rounded, so 1.000 does not mean certainty. No live data or production accuracy is claimed.

[Apache 2.0](../LICENSE) covers the project code. Upstream data and models keep their own terms.
