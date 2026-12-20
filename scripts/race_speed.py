"""Run the race 7 times each in turn, check that both show the same bars, and compare medians. Writes results/race.json."""

import json
import pathlib
import statistics
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
COMMANDS = {"python": [sys.executable, "python/race.py"], "rattle": ["rattle/bazel-bin/race/race"]}

report = {}
for bars in ("1000", "4000", "8000"):
    micros = {name: [] for name in COMMANDS}
    shown = set()
    for _ in range(7):
        for name, command in COMMANDS.items():
            run = subprocess.run([*command, bars, "42", "60"], cwd=ROOT, capture_output=True, text=True, check=True)
            frames = [line.split(" ", 1) for line in run.stdout.splitlines()]
            shown.add("\n".join(frame[1] for frame in frames))
            micros[name].append(int(frames[-1][0]))
    assert len(shown) == 1, "the two races show different bars"
    heights = [int(it) for it in shown.pop().splitlines()[-1].split()[1:]]
    assert heights == sorted(heights)
    medians = {name: statistics.median(runs) for name, runs in micros.items()}
    report[bars] = {"micros": micros, "median_micros": medians}

# Python's own sort, which is written in C, on the largest race.
sys.path.insert(0, str(ROOT / "python"))
state, heights = 42, []
for _ in range(8000):
    state = (state * 1103515245 + 12345) % 2147483648
    heights.append(state // 65536 % 1000)
runs = []
for _ in range(7):
    copy = list(heights)
    clock = time.perf_counter_ns()
    copy.sort()
    runs.append((time.perf_counter_ns() - clock) // 1000)
report["8000"]["python_builtin_sort_micros"] = runs
(ROOT / "results").mkdir(exist_ok=True)
(ROOT / "results/race.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
