# TabPFN Workshop

[Explore 18 decision studies](STUDIES.md) · [Run the comparisons](studies.py)

**[Try all 18 interactive demos](https://himanshu748.github.io/tabpfn-workshop/)** · [Run the offline checks](test_projects.py)

[Replay methods, inputs and validation results](LABS.md)

All 18 demo pages include a silent 2-minute 48-second walkthrough with chapter controls, a transcript, and a separate short clip. The interactive controls let you explore the evidence at your own pace.

All 18 projects have dedicated public repositories. This gallery retains the original project folders for reproducibility. Each replay links to the corresponding source and reproduction instructions. The additional tools use recorded experiments except for the two local CSV agents, which run TabPFN on CPU.

| Door | Original demo | Additional demos |
|---|---|---|
| 1 | [Scale Atlas](https://himanshu748.github.io/tabpfn-workshop/atlas/) | [The cost of a missed tip](https://himanshu748.github.io/tabpfn-workshop/missed/) · [Context dispatch](https://himanshu748.github.io/tabpfn-workshop/dispatch/) |
| 3 | [Autofit Arena](https://himanshu748.github.io/tabpfn-workshop/arena/) | [Trial gate](https://himanshu748.github.io/tabpfn-workshop/gate/) · [Retention desk](https://himanshu748.github.io/tabpfn-workshop/serve/) |
| 8 | [Thinking Compass](https://himanshu748.github.io/tabpfn-workshop/compass/) | [Nine more correct](https://himanshu748.github.io/tabpfn-workshop/uncertainty/) · [Label correction guard](https://himanshu748.github.io/tabpfn-workshop/guard/) |
| 10 | [Predictive Data Agent](https://himanshu748.github.io/tabpfn-workshop/agent/) | [Spare shelf](https://himanshu748.github.io/tabpfn-workshop/parts/) · [Orchard rounds](https://himanshu748.github.io/tabpfn-workshop/orchard/) |
| 15 | [NestedRel](https://himanshu748.github.io/tabpfn-workshop/nested/) | [Build queue](https://himanshu748.github.io/tabpfn-workshop/triage/) · [Minimum view](https://himanshu748.github.io/tabpfn-workshop/schema/) |
| 17 | [Tabby Senses](https://himanshu748.github.io/tabpfn-workshop/tabby/) | [Parcel checkpoint](https://himanshu748.github.io/tabpfn-workshop/inspection/) · [Repair cart dispatch](https://himanshu748.github.io/tabpfn-workshop/crew/) |

## Verify the evidence

Run these from the checkout root with Python 3.12. The first command uses only the standard library and local inputs. The second reads five public result files from exact GitHub revisions and checks eight project outputs against their recorded sources. Neither command performs hosted inference.

```sh
python verify.py
python verify.py --fetch
```

To supply the five result files locally, run `python verify.py --source-dir /path/to/results`. The paths and revisions are listed in [verify.py](verify.py). These checks verify the downstream calculations. Retraining and hosted inference are separate steps in the individual project guides.

See each project folder for dependencies, limitations and data provenance. [Apache 2.0](LICENSE) covers project code. Upstream models and datasets retain their terms.
