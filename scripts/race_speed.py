"""Sort the same bars 7 times with each program in turn, check that both show the same, and compare medians.

Writes results/race.json. The programs are the ones that the page runs.
"""

import json
import pathlib
import statistics
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PYTHON, RATTLE = [sys.executable, "python/race.py"], ["rattle/bazel-bin/race/race"]
FRAMES = 60


def run(command, text):
    return subprocess.run(command, cwd=ROOT, input=text, capture_output=True, text=True, check=True).stdout.splitlines()


report = {}
for bars in ("1000", "4000", "12000"):
    micros = {"python": [], "rattle": []}
    shown = set()
    for _ in range(7):
        for name, command in (("python", PYTHON), ("rattle", RATTLE)):
            frames = [line.split(" ", 1) for line in run([*command, "step", bars, "42", str(FRAMES)], "go\n" * FRAMES)]
            assert len(frames) == FRAMES + 1
            shown.add("\n".join(frame[1] for frame in frames))
            micros[name].append(int(frames[-1][0]))
    assert len(shown) == 1, "the two programs show different bars"
    done, *heights = map(int, shown.pop().splitlines()[-1].split())
    assert done == int(bars) and heights == sorted(heights)
    report[bars] = {"micros": micros, "median_micros": {name: statistics.median(it) for name, it in micros.items()}}

# How many sorts of 60,000 bars fit in two seconds.
report["laps_in_2_s_of_60000"] = {
    "python_builtin": int(run([*PYTHON, "laps", "60000", "42"], "2000000\n")[0]),
    "rattle_insertion": int(run([*RATTLE, "laps", "60000", "42"], "2000000\n")[0]),
}
(ROOT / "results").mkdir(exist_ok=True)
(ROOT / "results/race.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
