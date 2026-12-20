# Orchard rounds

**Where should four inspectors start?** The zone rule picks L205 at 0.018 while L208 at 0.842 waits. This makes the cost of geographic coverage visible. Scores on these invented lots are illustrative.

**[▶ Watch and try the interactive replay](https://himanshu748.github.io/tabpfn-workshop/orchard/)** · [Download MP4](https://raw.githubusercontent.com/himanshu748/tabpfn-workshop/main/orchard/demo.mp4) · [Actual terminal output](transcript.txt) · [Code](run.py)

## [How much spoilage does wider coverage miss?](study.md)

Across 20 batches per split, zone-first inspection averaged 20.4 additional zone visits but found 7.6 fewer spoiled lots than risk-first inspection.

[Reproduce the comparison](../STUDIES.md)

![Results](result.png)

## Out-of-fold check

On 200 synthetic rows, five-fold validation gave 0.9826 ROC AUC and 0.0505 Brier score against a 0.1925 prevalence baseline. Lower Brier is better. The ten open cases have unknown outcomes. These results only describe the synthetic generator.

[Per-row predictions](scores.json) · [Reproduce the evaluation](../LABS.md)

## How it works

Qwen routes a forecast to TabPFN using heat, sugar content and storage age. The agent assigns one visit per zone before spending spare slots on the highest risks. Historical counts take a direct path.

## Run locally

From this directory with Python 3.12, run the following commands.

Install into a fresh virtual environment. On Linux CPU, install the CPU build of PyTorch first. The first prediction downloads public Qwen2.5-0.5B-Instruct and TabPFN v1 weights. No API key is needed. Only load trusted checkpoints.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python run.py example.csv "How many lots spoiled in the historical data?" --budget 4
python run.py example.csv "Which new lots are likely to spoil?" --budget 4
```

The supplied CSV contains 200 synthetic labelled examples and 10 future cases with blank targets. Use the same schema for another file, with numeric inputs and 0/1 outcomes. The target is fixed by the domain. The maximum file size is 1,000 rows. The agent supports historical positive counts and forecasts, not general spreadsheet questions. Explicit history counts bypass the model. Ambiguous mixed-time questions request clarification. Otherwise the local language model compares the A and B tokens, which can misroute unfamiliar phrasing. Only predictor columns reach TabPFN. Scores are uncalibrated and rounded, so 1.000 does not mean certainty. No live data or production accuracy is claimed.

[Apache 2.0](../LICENSE) covers the project code. Upstream data and models keep their own terms.
