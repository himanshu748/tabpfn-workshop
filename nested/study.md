# Which relationships actually help?

Differences use the events-only view as the reference. Adding parent text to the nested view lowered both scores. This is one time anchor, so the comparison does not establish stability over time.

| View | AP | Δ AP (pp) | ROC AUC | Δ AUC (pp) |
|---|---|---|---|---|
| events | 0.7766 | 0.0 | 0.8766 | 0.0 |
| structure | 0.782 | 0.54 | 0.8798 | 0.32 |
| nested | 0.7873 | 1.07 | 0.8828 | 0.62 |
| scalar | 0.7819 | 0.53 | 0.881 | 0.44 |
| all | 0.7843 | 0.77 | 0.8816 | 0.5 |

[Try the interactive demo](https://himanshu748.github.io/tabpfn-workshop/nested/) · [Reproduce the comparison](../STUDIES.md)
