# How much runtime uncertainty can the queue absorb?

Each cell is projected correct answers across four serial jobs. All 192 context combinations were checked for each of 24 scenarios. Reserve inflates every runtime before rounding up. This simulates repeated jobs using fixed measurements.

| Deadline (s) | No reserve | 20% reserve | 50% reserve |
|---|---|---|---|
| 20 | 60,142 | No fit | No fit |
| 40 | 60,390 | 60,390 | 60,310 |
| 60 | 60,419 | 60,390 | 60,390 |
| 90 | 60,448 | 60,448 | 60,419 |
| 130 | 60,477 | 60,477 | 60,448 |
| 200 | 60,509 | 60,503 | 60,503 |
| 300 | 60,567 | 60,541 | 60,509 |
| 430 | 60,599 | 60,599 | 60,567 |

[Try the interactive demo](https://himanshu748.github.io/tabpfn-workshop/dispatch/) · [Reproduce the comparison](../STUDIES.md)
