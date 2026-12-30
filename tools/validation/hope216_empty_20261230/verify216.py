"""Repeat both wrappers in private scratch using the existing native extension."""

from pathlib import Path
import sys, json
import fdmr_py

import candidate
import element_widths
from contract import HERE, sha, save, ACTUAL, ROOT

ARTIFACTS = {
    "before.json": "179a3f15930a042f45b92fb31e8f29f4a27991c9e2d676232ac4f8f8c76b5b2e",
    "after.json": "1168a109ff518f7fd8b6adad748fe3172a127af0c2148fb7e10076013a5b2e52",
    "widths.json": "587dbcae2ef4805e32f6fc9b9039662110a6b636bc2df8ace1fd1a9a888f8337",
}


def read(key):
    return json.loads((HERE / key).read_bytes())


def check(folder, source):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    assert folder.is_dir() and not folder.is_relative_to(ROOT)
    before = sha(ACTUAL)
    assert all(sha(HERE / p) == h for p, h in ARTIFACTS.items())
    prior = HERE.parent / "native_element_time_20261230"
    old = {k: sha(prior / k) for k in ("clock.json", "clock_test.py")}
    native = [
        p for p in Path(fdmr_py.__file__).parent.glob("fdmr_py*.so") if p.is_file()
    ]
    assert len(native) == 1
    candidate.run(folder, source)
    assert candidate.baseline(folder / "tested_after.py") == candidate.baseline(
        folder / "tested_before.py"
    )
    element_widths.run(folder, source)
    assert all(sha(HERE / p) == h for p, h in ARTIFACTS.items())
    assert sha(ACTUAL) == before
    assert all(sha(prior / k) == h for k, h in old.items())
    stats = {}
    for file in ("before.json", "after.json"):
        results = read(file)["cases"]
        stats[file] = {
            k: sum(s["status"] == k for s in results)
            for k in ("pass", "restricted", "exception")
        }
    assert stats["before.json"] == {"pass": 51, "restricted": 10, "exception": 37}
    assert stats["after.json"] == {"pass": 88, "restricted": 10, "exception": 0}
    checks = read("widths.json")
    rows = [r for series in checks["cases"].values() for r in series]
    assert len(rows) == 40
    stats["widths.json"] = {
        label: {
            k: sum(s[label] == k for s in rows)
            for k in ("pass", "restricted", "exception")
        }
        for label in ("current", "candidate")
    }
    assert stats["widths.json"]["candidate"] == {
        "pass": 34,
        "restricted": 6,
        "exception": 0,
    }
    files = {
        p.name: sha(p)
        for p in sorted(HERE.iterdir())
        if p.is_file() and p.name != "checks.json"
    }
    save(
        dict(
            results=stats,
            files=files,
            prior=old,
            native_module_sha256=sha(native[0]),
            element_columns=checks["widths"],
            native_clock_contract="post-step arrays and initial plus completed channel point rows",
        ),
        HERE / "checks.json",
    )
    print(
        "Verified 98 wrapper cases and 40 width checks. All baseline, candidate and prior-clock hashes matched."
    )


if __name__ == "__main__":
    check(
        Path(sys.argv[1]).resolve(), Path(sys.argv[2]) if len(sys.argv) > 2 else ACTUAL
    )
