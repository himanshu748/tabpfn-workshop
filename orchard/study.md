# How much spoilage does wider coverage miss?

Each policy gets four inspections per batch. Hits count spoiled lots found. Visits sum distinct zones per batch across twenty batches. Local TabPFN v1 scored each batch out of fold. All five seeds reuse the same 200 synthetic rows.

| Seed | Zone hits | Risk hits | Zone visits | Risk visits |
|---|---|---|---|---|
| 17 | 41 | 51 | 79 | 59 |
| 29 | 41 | 50 | 75 | 57 |
| 41 | 41 | 47 | 76 | 56 |
| 53 | 43 | 49 | 78 | 58 |
| 79 | 41 | 48 | 77 | 53 |
| Mean | 41.4 | 49 | 77 | 56.6 |

[Try the interactive demo](https://himanshu748.github.io/tabpfn-workshop/orchard/) · [Reproduce the comparison](../STUDIES.md)
