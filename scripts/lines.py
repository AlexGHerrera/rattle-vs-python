"""Count the lines that aren't blank or only a comment. Writes results/lines.json."""

import ast
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def python_lines(path, names=None):
    """The lines of a file's functions and constants, without docstrings. `names` picks some functions."""
    source = (ROOT / path).read_text()
    skipped, picked = set(), set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.Module, ast.FunctionDef)) and ast.get_docstring(node) is not None:
            skipped |= set(range(node.body[0].lineno, node.body[0].end_lineno + 1))
        if isinstance(node, ast.FunctionDef) and names and node.name in names:
            picked |= set(range(node.lineno, node.end_lineno + 1))
    return sum(1 for number, line in enumerate(source.splitlines(), 1)
               if line.strip() and not line.strip().startswith("#") and number not in skipped
               and (not names or number in picked))


def rattle_lines(path):
    """The lines of code, and those of contracts."""
    code = contracts = 0
    inside = False
    for line in (ROOT / path).read_text().splitlines():
        text = line.strip()
        if not text or text.startswith("//"):
            continue
        if inside or text.startswith(("requires", "ensures")):
            contracts += 1
            inside = text.count("{") > text.count("}") if not inside else text != "}"
        else:
            code += 1
    return code, contracts


def antt_lines(*paths):
    return sum(1 for path in paths for line in (ROOT / path).read_text().splitlines()
               if line.strip() and not line.strip().startswith("--"))


report = {}
for name, crate, python in (
        ("stock", "stock", python_lines("python/stock.py")),
        ("sort", "race_sort", python_lines("python/race.py", {"insert", "sort_some"}))):
    code, contracts = rattle_lines(f"rattle/{crate}/src/lib.rt")
    report[name] = {
        "python_code": python, "rattle_code": code, "rattle_contracts": contracts,
        "rattle_specs": antt_lines(f"rattle/{crate}/specs/Lib.antt"),
        "rattle_proofs": antt_lines(f"rattle/{crate}/proofs/Lib.antt", f"rattle/{crate}/proofs/Invariants.antt")}
report["stock"]["python_tests"] = python_lines("python/tests/test_examples.py")
report["stock"]["python_property_tests"] = python_lines("python/tests/test_properties.py")
(ROOT / "results").mkdir(exist_ok=True)
(ROOT / "results/lines.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
