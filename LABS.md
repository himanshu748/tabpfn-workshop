# Reproduce the interactive demos

[Open the workshop](https://himanshu748.github.io/tabpfn-workshop/)

The browser recalculates decisions from recorded inputs. It makes no inference requests. A replay changes the decision policy while keeping predictions fixed. Multiple projects use the same experiment, so their results should not be counted as independent model evaluations.

| Door | Evidence | What to try |
| --- | --- | --- |
| 01 | [Taxi holdouts](missed/trials.json) | Compare the month at 30 and 110 seconds. Then vary the penalty for a missed tip or add runtime reserve to four serial jobs. |
| 03 | [Autofit trials](serve/session.json) | Switch balanced accuracy to ROC AUC. Inspect why a gain can fail the gate. Lower the call limit until the desk abstains. |
| 08 | [Thinking runs](guard/bench.csv) | Compare the time spent for nine more correct answers on Covertype. Vary the unobserved pairing or correct five labels. The two sensitivity analyses answer different questions. |
| 10 | [Agent](https://github.com/himanshu748/predictive-data-agent), [parts](parts/scores.json), [fruit](orchard/scores.json) | Trace two recorded Telco questions. Compare the best affordable spare set with risk alone. Switch orchard policy with four slots and check which zone loses coverage. |
| 15 | [View ablation](schema/run.py), [queue inputs](triage/run.py) | Allow parent text without child text. Compare the AP winner with the lowest-loss queue under a 320-alert cap. |
| 17 | [Drift](crew/drift.json), [mixed](crew/mixed.json) | Compare first flags at tick 60. Add inspection delay or reduce cart capacity. These are simulations using fixed alarms, with no feedback to robot dynamics. |

## Run the checks

From the checkout root with Python 3.12, run the following commands. The browser test uses a local Chromium executable. Set CHROMIUM to its path if needed.

```sh
python build_data.py
python test_projects.py
python -m pip install playwright
python -m playwright install chromium
python test_labs.py
```

Open index.html locally to explore. The static bundle is built from the input files above. The browser test exercises the controls and reset buttons at 360 and 1280 pixels. The Python tests separately check reference calculations.

## Recompute both local forecasts

In a fresh Linux CPU environment, run the commands below. The first inference downloads the legacy TabPFN checkpoint. No language model is needed for this numerical check. Each project's run.py also demonstrates question routing.

```sh
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.6.0
python -m pip install scikit-learn==1.6.1 requests
python -m pip install --no-deps tabpfn==0.1.11
OMP_NUM_THREADS=3 python score_cases.py
python build_data.py
```

The scorer fits on all 200 labelled examples for the ten open cases. Separately, stratified five-fold validation holds each labelled row out once. Each baseline uses only that fold's training prevalence. Seed 17 fixes the splits and classifier. Each scores.json contains all case probabilities, out-of-fold scores, labels and baselines. The simulations use the first three numeric features only. Costs, downtime and zones enter the decision after inference.

| Synthetic table | Pooled ROC AUC | Brier score ↓ | Baseline Brier ↓ |
| --- | ---: | ---: | ---: |
| Spare parts | 0.9883 | 0.0428 | 0.1949 |
| Fruit lots | 0.9826 | 0.0505 | 0.1925 |

These numbers describe simple synthetic examples with strong signals. They do not establish field performance, calibration on future data or the value of an intervention. The CPU examples use TabPFN v1. The original Telco agent demonstrates TabPFN-4 separately.

## Follow-up checks for Doors 3 and 10

The Arena replay adds a second experiment under the original trial leaderboard. It uses the [local threshold results](https://github.com/himanshu748/autofit-arena/blob/d3ab0a1f7b06bcc8ed4f3a641b31daff49c8f769/results/threshold_transfer.json). Each threshold's loss equals false positives plus the selected miss cost times false negatives. The metric selector affects the original trials, while the cost slider affects only the local check.

The agent selector contains the recorded questions, routes, SQL or targets and answers from [the three current evaluations](https://github.com/himanshu748/predictive-data-agent/tree/9ccd79aacad1084a47eacba71559d475096451dd/results). The inputs are after_dev.json, after_regression.json and transfer_regression.json. No CSV leaves the browser when selecting a question. The repository includes instructions to run on a different table.
