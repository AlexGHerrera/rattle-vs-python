"""Replay the same million moves with both engines, 7 times each in turn, and compare medians. Writes results/speed.json."""

import json
import pathlib
import statistics
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
COUNT = "1000000"
COMMANDS = {"python": [sys.executable, "python/bench.py", COUNT], "rattle": ["rattle/bazel-bin/bench/bench", COUNT]}

micros = {name: [] for name in COMMANDS}
answers = set()
for _ in range(7):
    for name, command in COMMANDS.items():
        run = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=True)
        answers.add(run.stdout)
        micros[name].append(int(run.stderr))
assert len(answers) == 1, answers
medians = {name: statistics.median(runs) for name, runs in micros.items()}
report = {"moves": int(COUNT), "micros": micros, "median_micros": medians, "python": sys.version,
          "times_faster": round(medians["python"] / medians["rattle"], 1)}
(ROOT / "results/speed.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
