"""Check decision claims, negative controls and invalid trial inputs."""

import json
from pathlib import Path

from studies import code, generate, read


def check():
    comparisons = generate()
    rows = {k: v["rows"] for k, v in comparisons.items()}
    assert rows["atlas"][-1][2:4] == [32, 73.76]
    assert rows["missed"][-1][2] == "always positive"
    assert rows["dispatch"][4][2:] == ["60,477", "60,448"]
    assert rows["arena"][1][3:] == [47, 76]
    assert rows["gate"][0][1] == 0.1631
    assert rows["serve"][3][1:] == [
        "numeric_interactions_balanced",
        "baseline",
        "baseline",
    ]
    assert rows["compass"][1][-1] == "203,965"
    assert rows["uncertainty"][0][3:5] == [4, 5]
    assert rows["guard"][0][3] == 4 and rows["guard"][1][3] == 1
    assert rows["agent"][-1][1:] == [16, 16, "6/6", "10/10"]
    assert all(r[1] > r[2] for r in rows["parts"])
    assert rows["parts"][-1][1:3] == [563.8, 540.6]
    assert rows["orchard"][-1][1:] == [41.4, 49, 77, 56.6]
    assert rows["nested"][2][2] == 1.07
    assert rows["schema"][1][2:] == [2, 0, 0.53]
    assert rows["triage"][-1][1:] == [
        "nested",
        "events",
        "events",
        "windowGBDT",
        "windowGBDT",
    ]
    assert [r[4] for r in rows["tabby"][:2]] == [22, 1]
    assert [rows["inspection"][i][-1] for i in (1, 5)] == [14, 1]
    assert [rows["crew"][i][2] for i in (2, 6)] == [200, 128]
    for key, study in comparisons.items():
        page = Path(key, "index.html").read_text()
        assert 'id="study"' in page and 'href="#study"' in page
        assert Path(key, "study.md").read_text().startswith("# " + study["title"])
    trial = code("gate")["audit"]
    session = read("gate/session.json")
    for value in (float("nan"), float("inf"), None, -1):
        trial_rows = [session[0], dict(session[1], roc_auc=value)]
        assert not trial(trial_rows, "balanced_accuracy", 0.06, 8)
    robust = code("serve")["route"]
    assert robust(session, 0.26, 400, 0.05)["action"] == "baseline"
    for name in ("parts", "orchard"):
        scores = json.loads(Path(name, "validation.json").read_text())
        original = read(name + "/scores.json")["folds"]
        first = {k: v for fold in scores["17"] for k, v in fold.items()}
        assert max(abs(first[r["id"]] - r["prediction"]) for r in original) < 1e-4
    print("All 18 study checks passed")


if __name__ == "__main__":
    check()
