# Decision studies

Each link opens one comparison. Run `python studies.py` in the repository root with Python 3.12 to rebuild the 18 tables from the checked-in inputs. Run `python test_studies.py` to verify the numerical claims. Neither command requires a key.

## [What did the last rows buy?](atlas/study.md)

Going from 500,000 rows to the full month added 32 correct answers on 20,000 trips and took 73.76 extra seconds.

## [When should you skip the model?](missed/study.md)

When a miss costs five false alarms, always predicting a positive tip beats every measured fixed threshold in both windows.

## [How much runtime uncertainty can the queue absorb?](dispatch/study.md)

At 130 seconds, increasing the reserve from 20% to 50% costs 29 projected correct answers. The scheduler matched exhaustive search in all 24 scenarios.

## [What changed behind the leaderboard?](arena/study.md)

Balancing caught 47 more churners and added 76 false calls on the original validation set. Ranking quality stayed unchanged.

## [How close was each trial to rejection?](gate/study.md)

The winner cleared the required lift by only 0.1631 percentage points. Raising the gate from 6.0 to 6.2 points blocks every trial.

## [Which call plan survives a prevalence shift?](serve/study.md)

With 400 calls, the interaction trial fits at 26% churn. Allowing churn to vary from 21% to 31% leaves only the baseline within capacity.

## [What does each additional correct prediction cost?](compass/study.md)

Adult used 203,965 extra tokens per net additional correct answer. Its balanced accuracy fell, so the preferred mode depends on the metric.

## [How few reversals would change the conclusion?](uncertainty/study.md)

Five reversals would push the Covertype exact p-value above 0.05 even with nine net gains. Without paired predictions the result is unresolved.

## [How much of the gain survives an audit?](guard/study.md)

The Covertype gain survives any four corrected labels. Adult survives one. With the stated housing bounds, even one edit could erase the guarantee.

## [Did the route lead to the right answer?](agent/study.md)

The fallback router chose the right route on all 16 additional questions, yet four lookups initially failed. All 16 now pass as regression checks.

## [Did the spares cover actual failures?](parts/study.md)

The optimized policy beat risk-first buying on all five splits, averaging 23.2 extra simulated hours covered per 200 labelled parts.

## [How much spoilage does wider coverage miss?](orchard/study.md)

Across 20 batches per split, zone-first inspection averaged 20.4 additional zone visits but found 7.6 fewer spoiled lots than risk-first inspection.

## [Which relationships actually help?](nested/study.md)

Adding child structure improved average precision by 0.54 percentage points. Adding child text raised the gain to 1.07 points. Adding parent text then reduced it.

## [What survives each projection?](schema/study.md)

The structure-only projection keeps both child links and no text lengths. Its recorded average precision trails the best view by 0.53 percentage points.

## [When does the ranking winner lose the queue?](triage/study.md)

At 400 available alerts, the preferred queue moves from nested to events to the hand-built baseline as the penalty for a miss increases.

## [When did the first warning arrive?](tabby/study.md)

Within one simulated second of drift onset, TabPFN had flagged all 22 affected joints. The rule had flagged one. These are first warnings, before the controller confirmation step.

## [Does a late warning still help?](inspection/study.md)

With 0.8 seconds of delay, the model caught 14 extra at-risk parcels under drift but only one extra under mixed faults.

## [Does the result depend on station order?](crew/study.md)

With four carts, the model reduced fault time in all 200 drift layouts and 128 of 200 mixed layouts. With two carts under mixed faults, the rule won on average.

## Scope and reproducibility

The six doors use different underlying experiments. Some projects share recorded inputs within a door. These comparisons measure separate operational or statistical questions. They do not represent 18 independent model training experiments.

The scripts read the taxi trials, Autofit session, Thinking summary, linked-view scores and joint warning traces described in [LABS.md](LABS.md). The routing summaries in [agent/checks.json](agent/checks.json) are taken from the summary fields of the [four agent result files](https://github.com/himanshu748/predictive-data-agent/tree/9ccd79aacad1084a47eacba71559d475096451dd/results) with matching stems. They include the initial and corrected transfer evaluations.

For Spare Shelf and Orchard Rounds, use the legacy CPU environment described in [LABS.md](LABS.md). Run `OMP_NUM_THREADS=3 python repeat_scores.py`, then `python studies.py`. Five seeds each generate five stratified folds per project. Each model fits on 160 labelled rows and scores the remaining 40. Each test fold is split into four ten-row batches in source order. All decisions within a batch use the same model, which saw none of its labels. The 10 future rows are excluded. Compare the linked [part forecasts](parts/validation.json) and [lot forecasts](orchard/validation.json) with the example tables by ID. Repeated seeds measure sensitivity to the split on synthetic data. They cannot establish performance in a real warehouse.

For robot layouts, the model and rule receive identical permutations of the recorded arm traces within each comparison. The simulator uses the existing one-tick travel cost and ten-tick service time. The robot controller, parcel inspection and cart scheduling measure different outcomes.
