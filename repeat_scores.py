"""Repeated cross-fitting for decision evaluation. Run in the score_cases.py environment."""

import csv
import json
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedKFold
from tabpfn import TabPFNClassifier


def repeat(folder, features, target):
    rows = [r for r in csv.DictReader(Path(folder, "example.csv").open()) if r[target]]
    x = np.array([[float(row[c]) for c in features] for row in rows])
    y = np.array([int(row[target]) for row in rows])
    result = {}
    for seed in (17, 29, 41, 53, 79):
        splits = StratifiedKFold(5, shuffle=True, random_state=seed)
        sessions = []
        for train, test in splits.split(x, y):
            assert not set(train).intersection(test)
            model = TabPFNClassifier(
                device="cpu", N_ensemble_configurations=3, seed=seed
            )
            model.fit(x[train], y[train])
            p = model.predict_proba(x[test])[:, 1]
            sessions.append(
                {
                    rows[i]["id"]: round(float(v), 7)
                    for i, v in zip(test, p, strict=True)
                }
            )
        result[str(seed)] = sessions
        print(folder, seed, flush=True)
    Path(folder, "validation.json").write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    repeat("parts", ["wear", "hours", "vibration"], "failed")
    repeat("orchard", ["heat", "brix", "age_days"], "spoiled")
