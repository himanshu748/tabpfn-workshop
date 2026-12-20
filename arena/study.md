# What changed behind the leaderboard?

The same 600 validation cases drove model selection. Counts are reconstructed from full-precision scores assuming churn is the minority class. This historical session predates the training-only frequency fix.

| Trial | Caught | False calls | Extra caught | Extra false calls |
|---|---|---|---|---|
| baseline | 85 | 37 | 0 | 0 |
| balance_probs | 132 | 113 | 47 | 76 |
| numeric_interactions_balanced | 130 | 110 | 45 | 73 |
| frequency_balanced | 130 | 111 | 45 | 74 |
| drop_ids_balanced | 129 | 113 | 44 | 76 |

[Try the interactive demo](https://himanshu748.github.io/tabpfn-workshop/arena/) · [Reproduce the comparison](../STUDIES.md)
