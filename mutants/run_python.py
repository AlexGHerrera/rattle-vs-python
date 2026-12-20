"""Run the example tests and the property tests against each bug. Writes results/python.json."""

import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

from mutants import MUTANTS, python_mutant

ROOT = pathlib.Path(__file__).resolve().parent.parent


def passes(folder, test):
    run = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", f"tests/{test}"],
        cwd=folder, capture_output=True, text=True, timeout=900)
    assert run.returncode in (0, 1), run.stdout + run.stderr  # Anything else isn't a test's verdict.
    return run.returncode == 0


def check(mutant):
    source = (ROOT / "python/stock.py").read_text()
    with tempfile.TemporaryDirectory() as temp:
        folder = pathlib.Path(temp) / "python"
        shutil.copytree(ROOT / "python", folder, ignore=shutil.ignore_patterns("__pycache__", ".hypothesis"))
        if mutant:
            (folder / "stock.py").write_text(python_mutant(source, mutant))
        return {"examples": passes(folder, "test_examples.py"), "properties": passes(folder, "test_properties.py")}


with ThreadPoolExecutor(3) as pool:
    results = list(pool.map(check, [None, *MUTANTS]))
assert results[0] == {"examples": True, "properties": True}, "the correct engine has to pass"
report = {mutant[0]: {arm: not ok for arm, ok in result.items()} for mutant, result in zip(MUTANTS, results[1:])}
(ROOT / "results").mkdir(exist_ok=True)
(ROOT / "results/python.json").write_text(json.dumps(report, indent=2) + "\n")
for name, caught in report.items():
    print(f"{name:34} examples={'caught' if caught['examples'] else 'MISSED'}  properties={'caught' if caught['properties'] else 'MISSED'}")
for arm in ("examples", "properties"):
    print(arm, sum(caught[arm] for caught in report.values()), "/", len(report))
