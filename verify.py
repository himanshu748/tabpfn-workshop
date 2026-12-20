"""Verify saved studies and optionally compare against original result files."""

import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
SOURCES = [
    [
        "tabpfn4-scale-atlas",
        "e8ddcca23007e7bc243a5bdce092a863c4726c31",
        "scale_week.jsonl",
        "scale_month.jsonl",
    ],
    ["autofit-arena", "85aefb733e0d67893486a79c0db3cb402e8c2ae1", "experiments.jsonl"],
    [
        "tabpfn-thinking-compass",
        "61723d3171b9d77bf2206015acae715b4bef7f0e",
        "benchmark_summary.csv",
    ],
    [
        "tabpfn-rel-nested-gharchive",
        "d8ef486566dd225974281c6470382139cd3b135c",
        "tabpfn_rel_nested.json",
    ],
]


def run(script, *args):
    return subprocess.run(
        [sys.executable, script, *args],
        cwd=ROOT,
        check=True,
        text=True,
        capture_output=True,
    ).stdout


def verify_sources(folder):
    pairs = [
        (
            ["missed", "dispatch"],
            [
                "--week",
                folder / "scale_week.jsonl",
                "--month",
                folder / "scale_month.jsonl",
            ],
        ),
        (["gate", "serve"], ["--input", folder / "experiments.jsonl"]),
        (["guard", "uncertainty"], ["--file", folder / "benchmark_summary.csv"]),
        (["triage", "schema"], ["--nested", folder / "tabpfn_rel_nested.json"]),
    ]
    for keys, args in pairs:
        for key in keys:
            script = key + "/run.py"
            if run(script) != run(script, *args):
                raise ValueError(f"{key} output differs from the upstream replay")
            print(key, "matches the original input replay")
    for meter in ("tokens", "delta"):
        args = ["--json", "--tokens", "500000", "--meter", meter]
        if run("dispatch/run.py", *args) != run("dispatch/run.py", *args, *pairs[0][1]):
            raise ValueError("Token plan differs from the original input replay")
    print("Both cost policies matched at 500,000 tokens")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group()
    group.add_argument(
        "--fetch", action="store_true", help="Read pinned public results from GitHub"
    )
    group.add_argument(
        "--source-dir",
        type=Path,
        help="Local directory containing the five source files",
    )
    opts = cli.parse_args()
    if sys.flags.optimize:
        cli.error("Checks require assertions. Run without -O")
    for script in ["test_projects.py", "dispatch/test_budget.py", "test_studies.py"]:
        print(run(script).strip().splitlines()[-1])
    if opts.source_dir:
        verify_sources(opts.source_dir.resolve())
    if opts.fetch:
        with TemporaryDirectory() as temp:
            for repo, revision, *files in SOURCES:
                for filename in files:
                    url = f"https://raw.githubusercontent.com/himanshu748/{repo}/{revision}/results/{filename}"
                    with urlopen(url, timeout=30) as response:
                        Path(temp, filename).write_bytes(response.read())
            verify_sources(Path(temp))


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        print(error.stderr, file=sys.stderr)
        raise SystemExit(error.returncode) from error
