# What did the last rows buy?

Each row compares a sample to the full window on the same 20,000 later trips. The last column divides added wall time by net additional correct answers. Timings are single runs on different hardware across windows.

| Window | Sample | Extra correct | Extra sec | Sec per net gain |
|---|---|---|---|---|
| week | 25,000 | 106 | 42.7 | 0.4 |
| week | 100,000 | 26 | 36.35 | 1.4 |
| month | 25,000 | 117 | 96.9 | 0.83 |
| month | 100,000 | 61 | 94.81 | 1.55 |
| month | 500,000 | 32 | 73.76 | 2.31 |

[Try the interactive demo](https://himanshu748.github.io/tabpfn-workshop/atlas/) · [Reproduce the comparison](../STUDIES.md)
