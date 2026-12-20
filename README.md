# TabPFN Workshop

[Explore 18 decision studies](STUDIES.md) · [Run the comparisons](studies.py)

**[Try all 18 interactive demos](https://himanshu748.github.io/tabpfn-workshop/)** · [Run the offline checks](test_projects.py)

[Replay methods, inputs and validation results](LABS.md)

Each door starts with a project hosted in its own repository. Each replay links to the corresponding source and reproduction instructions. The additional tools use recorded experiments except for the two local CSV agents, which run TabPFN on CPU.

| Door | Original demo | Additional demos |
|---|---|---|
| 1 | [Scale Atlas](https://himanshu748.github.io/tabpfn-workshop/atlas/) | [The cost of a missed tip](https://himanshu748.github.io/tabpfn-workshop/missed/) · [Context dispatch](https://himanshu748.github.io/tabpfn-workshop/dispatch/) |
| 3 | [Autofit Arena](https://himanshu748.github.io/tabpfn-workshop/arena/) | [Trial gate](https://himanshu748.github.io/tabpfn-workshop/gate/) · [Retention desk](https://himanshu748.github.io/tabpfn-workshop/serve/) |
| 8 | [Thinking Compass](https://himanshu748.github.io/tabpfn-workshop/compass/) | [Nine more correct](https://himanshu748.github.io/tabpfn-workshop/uncertainty/) · [Label correction guard](https://himanshu748.github.io/tabpfn-workshop/guard/) |
| 10 | [Predictive Data Agent](https://himanshu748.github.io/tabpfn-workshop/agent/) | [Spare shelf](https://himanshu748.github.io/tabpfn-workshop/parts/) · [Orchard rounds](https://himanshu748.github.io/tabpfn-workshop/orchard/) |
| 15 | [NestedRel](https://himanshu748.github.io/tabpfn-workshop/nested/) | [Build queue](https://himanshu748.github.io/tabpfn-workshop/triage/) · [Minimum view](https://himanshu748.github.io/tabpfn-workshop/schema/) |
| 17 | [Tabby Senses](https://himanshu748.github.io/tabpfn-workshop/tabby/) | [Parcel checkpoint](https://himanshu748.github.io/tabpfn-workshop/inspection/) · [Repair cart dispatch](https://himanshu748.github.io/tabpfn-workshop/crew/) |

Run `python test_projects.py` with Python 3.12 for the offline checks. See each project folder for dependencies, limitations and data provenance. [Apache 2.0](LICENSE) covers project code. Upstream models and datasets retain their terms.
