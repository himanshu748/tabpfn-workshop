# What does each additional correct prediction cost?

Compare each mode to off using the adjusted cost column. Adult gained three correct classifications but lost balanced accuracy. Housing predicts a continuous value, so it has no correct-count denominator.

| Dataset | Mode | Extra sec | Extra tokens | Tokens per net gain |
|---|---|---|---|---|
| covertype | medium | 1240.4 | 1,030,090 | 114,454 |
| adult | medium | 426.1 | 611,895 | 203,965 |
| california-housing | mini | 204.5 | 132,210 | RMSE only |
| california-housing | micro | 198.2 | 130,768 | RMSE only |
| california-housing | medium | 204.3 | 139,742 | RMSE only |

[Try the interactive demo](https://himanshu748.github.io/tabpfn-workshop/compass/) · [Reproduce the comparison](../STUDIES.md)
