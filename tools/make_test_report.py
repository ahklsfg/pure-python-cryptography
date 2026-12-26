"""Run pytest and generate a traceable Markdown report and spreadsheet table."""

import csv
from collections import defaultdict
import json
from pathlib import Path
import re
import subprocess
import sys
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
REQUIREMENTS = {
    "numtheory": "C1", "gf256": "C2", "aes": "C2", "aes_internal": "C2",
    "modes": "C3", "sha256": "C4", "mac": "C4", "rsa": "C5",
    "cli": "Final file tool", "compliance": "Course rules", "vectors": "Vector metadata",
}


def _status(case):
    return next((name for name in ("failure", "error", "skipped") if case.find(name) is not None),
                "passed")


def _module(case):
    return case.get("classname", "").rsplit(".", 1)[-1].removeprefix("test_")


def _vector_results(cases):
    results = {}
    for case in cases:
        name = case.get("name", "")
        parameter = re.search(r"\[(.+)\]$", name)
        if name.startswith("test_v1_") and parameter:
            results[_module(case), parameter[1]] = _status(case)
        elif name in {"test_v1_key_schedule", "test_v1_sbox", "test_v1_initial_add_round_key"}:
            results["aes_internal", name.removeprefix("test_v1_").replace("_", "-")] = _status(case)
    for path in sorted((ROOT / "tests/vectors").glob("*.json")):
        for vector in json.loads(path.read_text(encoding="utf-8")):
            key = (path.stem, vector["name"])
            yield (*key, vector["source"], results.get(key, "unrun"))


def _table(header, rows):
    def line(values):
        return "| " + " | ".join(str(value).replace("|", "\\|") for value in values) + " |"
    return "\n".join([line(header), line(["---"] * len(header)), *(line(row) for row in rows)])


def main():
    results_path = DOCS / "results.xml"
    results_path.unlink(missing_ok=True)
    completed = subprocess.run(
        [sys.executable, "-m", "pytest", f"--junitxml={results_path}", *sys.argv[1:]], cwd=ROOT
    )
    if not results_path.exists():
        return completed.returncode
    cases = list(ElementTree.parse(results_path).iter("testcase"))
    groups = defaultdict(list)
    for case in cases:
        groups[_module(case)].append(case)

    def count(group, method):
        states = [_status(case) for case in group if case.get("name", "").startswith(method)]
        return "/".join(str(states.count(status)) for status in ("passed", "failure", "error", "skipped"))

    summary = [
        (module, REQUIREMENTS.get(module, "Setup"), *(count(group, f"test_v{i}_") for i in range(1, 5)),
         f"{sum(float(case.get('time', '0')) for case in group):.2f}")
        for module, group in sorted(groups.items())
    ]
    vectors = list(_vector_results(cases))
    vector_header = ("Module", "Vector", "Source", "Result")
    with (DOCS / "VECTOR_RESULTS.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(vector_header)
        writer.writerows(vectors)
    details = [(_module(case), case.get("name", ""), _status(case), case.get("time", "0"))
               for case in cases]
    totals = ", ".join(f"{sum(_status(case) == state for case in cases)} {state}"
                       for state in ("passed", "failure", "error", "skipped"))
    contents = [
        "# Test results", f"Pytest exit status {completed.returncode}. Recorded totals: {totals}.",
        "V1–V4 columns show passed / failed / errors / skipped. Test durations are in seconds.",
        _table(("Module", "Requirement", "V1", "V2", "V3", "V4", "Seconds"), summary),
        "## Vector results", _table(vector_header, vectors),
        "## Individual results", _table(("Module", "Test", "Result", "Seconds"), details),
    ]
    (DOCS / "TEST_RESULTS.md").write_text("\n\n".join(contents) + "\n", encoding="utf-8")
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
