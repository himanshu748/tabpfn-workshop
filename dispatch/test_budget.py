"""Compare the deadline and token solver to direct enumeration."""

import itertools
import math
import runpy
from pathlib import Path

runner = runpy.run_path(str(Path(__file__).with_name("run.py")))
solve, data = runner["solve"], runner["data"]


def test_budget():
    count = 0
    for limit, reserve, meter, cap in itertools.product(
        [20, 60, 130, 430],
        [1, 1.2, 1.5],
        ["delta", "tokens"],
        [0, 60000, 100000, 180000, 500000, 1000000, 2000000, 7000000],
    ):
        jobs = [(limit, "month")] * 3 + [(limit, "week")]
        options = [[r for r in data[key] if r["model"] == "tabpfn4"] for _, key in jobs]
        feasible = []
        for combo in itertools.product(*options):
            seconds = sum(math.ceil(reserve * r["seconds"]) for r in combo)
            spent = sum(r[meter] for r in combo)
            if seconds <= limit and spent <= cap:
                feasible.append(
                    (sum(round(20000 * r["accuracy"]) for r in combo), -seconds, -spent)
                )
        answer = solve(jobs, reserve, cap, meter)
        actual = (
            None
            if answer is None
            else (answer[0], -answer[1][-1][2], -answer[1][-1][3])
        )
        assert actual == max(feasible, default=None)
        count += 1
    assert count == 192
    assert solve([(4, "month"), (100, "week")], 1.2, 7000000) is None
    assert solve([(100, "week"), (5, "month")], 1.2, 7000000)[1][0][0] == "month"


if __name__ == "__main__":
    test_budget()
    print("192 combinations verified plus two staggered deadline checks")
