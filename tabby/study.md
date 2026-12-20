# When did the first warning arrive?

Each column counts faulty joints flagged by that deadline, including early flags. This uses first warnings. The recorded failover controller waits for two consecutive signals. Early flags alone are not proof of better placement.

| Faults | Detector | Joints | By onset | +1 s | +2 s | +4 s |
|---|---|---|---|---|---|---|
| drift | TabPFN | 22 | 0 | 22 | 22 | 22 |
| drift | rule | 22 | 0 | 1 | 11 | 18 |
| mixed | TabPFN | 31 | 19 | 31 | 31 | 31 |
| mixed | rule | 31 | 15 | 30 | 30 | 31 |

[Try the interactive demo](https://himanshu748.github.io/tabpfn-workshop/tabby/) · [Reproduce the comparison](../STUDIES.md)
