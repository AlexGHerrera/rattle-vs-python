"""Build the Rattle engine with each bug. Writes results/rattle.json, and each refusal's log.

The correct engine has to build before and after, so that a broken machine doesn't count as a caught bug.
"""

import json
import pathlib
import subprocess
import time

from mutants import MUTANTS, rattle_mutant

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = ROOT / "rattle/stock/src/lib.rt"
LOGS = ROOT / "results/rattle-logs"


def build(name):
    start = time.perf_counter()
    run = subprocess.run(
        [ROOT / "kit/bin/bazel", "build", f"--disk_cache={pathlib.Path.home()}/bazel-disk", "//stock"],
        cwd=ROOT / "rattle", capture_output=True, text=True)
    (LOGS / f"{name}.log").write_text(run.stdout + run.stderr)
    # 1 is a failed build. Anything else is a problem with Bazel itself.
    assert run.returncode in (0, 1), run.stderr
    return run.returncode == 0, round(time.perf_counter() - start, 1)


LOGS.mkdir(parents=True, exist_ok=True)
original = SOURCE.read_text()
report = {}
try:
    assert build("correct-before")[0], "the correct engine has to build"
    for mutant in MUTANTS:
        SOURCE.write_text(rattle_mutant(original, mutant))
        built, seconds = build(mutant[0])
        report[mutant[0]] = {"proof": not built, "seconds": seconds}
        print(f"{mutant[0]:34} proof={'MISSED' if built else 'caught'}  {seconds} s", flush=True)
finally:
    SOURCE.write_text(original)
assert build("correct-after")[0], "the correct engine has to build again"
(ROOT / "results/rattle.json").write_text(json.dumps(report, indent=2) + "\n")
print("proof", sum(it["proof"] for it in report.values()), "/", len(report))
