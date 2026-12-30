"""Run one arm with scratch source, generated hourly files and a disposable ledger.

Use a Python environment with the repository's test dependencies. From the
09d0fc690 repository root pass the isolated arm directory and a fresh report
filename. The supplied directory must contain sea.py with the expected hash.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

import h5py
import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
COMMIT = "09d0fc6902d93c6a4c104b9246afa9932ac7e137"
ARM = {
    "control": "877ec8e9ba8119258d385437c138dfc33a3aa4bcd6181daed29774567f0d3ef1",
    "candidate": "0bd785b8c7f05073b30cbc13b599cb01dfe98ad77019ace5fb0e60e1af71001f",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Outcomes:
    def __init__(self):
        self.cases = {}

    def pytest_runtest_logreport(self, report):
        if report.when != "call":
            assert report.passed, report.nodeid
            return
        key = Path(report.location[0]).name + "::" + report.nodeid.split("::", 1)[1]
        assert key not in self.cases
        value = report.outcome
        if report.failed:
            value += " " + report.longrepr.reprcrash.message.split(":", 1)[0]
        self.cases[key] = value


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    source = args.arm.resolve() / "sea.py"
    arm = args.arm.name
    assert digest(source) == ARM[arm]
    # The unmodified copy travels separately. Refuse a different test fixture.
    receipts = re.findall(r"^- `(.+?)` . `([a-f0-9]{64})`", (HERE / "design.md").read_text(), re.M)
    assert len(receipts) == 7
    for name, expected in receipts:
        if name != "python/fdmr_runner/sea.py":
            assert digest(Path(name)) == expected, name

    tests = Path("python/tests").resolve()
    sys.path[:0] = [str(tests.parent), str(tests)]
    os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    with tempfile.TemporaryDirectory(prefix="generated-sea-") as scratch:
        os.environ["FDMR_DATA"] = scratch
        import fdmr_runner
        fdmr_runner.__path__.insert(0, str(source.parent))
        from fdmr_runner import sea
        assert Path(sea.__file__).resolve() == source
        assert digest(Path(sea.cmems.__file__)) == dict(receipts)["python/fdmr_adapters/cmems.py"]

        files = [tests / f"test_sea{suffix}.py" for suffix in ("", "_refresh", "_outage", "_component_retry")]
        outcomes = Outcomes()
        rc = pytest.main([
            "-q", "--rootdir", str(Path.cwd()), "--tb=line", "-p", "no:cacheprovider", "--basetemp", str(Path(scratch) / "tests"),
            "-k", "not test_rhine_mouths and not test_voordelta",
            str(HERE / "checks.py"), *(str(p) for p in files),
        ], plugins=[outcomes])
        assert rc in (0, 1)
    cases = outcomes.cases
    assert all(v != "skipped" for v in cases.values())
    omissions = {k: v for k, v in cases.items() if k.startswith("checks.py::test_recover_axis[")}
    assert len(omissions) == 30
    output = {
        "base": COMMIT, "arm": arm, "sea_sha256": ARM[arm],
        "environment": {"numpy": np.__version__, "h5py": h5py.__version__,
                        "pytest": pytest.__version__, "python": sys.version.split()[0]},
        "hashes": {f: digest(HERE / f) for f in ("design.md", "candidate.patch.txt", "checks.py", "probe.py")},
        "omission_pass": sum(v == "passed" for v in omissions.values()),
        "control_pass": sum(v == "passed" for k, v in cases.items() if k not in omissions),
        "cases": cases,
    }
    with args.report.open("x") as report:
        report.write(json.dumps(output, sort_keys=True, indent=2) + "\n")
    assert not rc if arm == "candidate" else rc == 1


if __name__ == "__main__":
    run()
