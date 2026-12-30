"""Prepare and compare an isolated wrapper correction. Never overwrite package source."""

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from contract import ACTUAL, BEFORE, HERE, ROOT, collect, save, sha, summary

PACK = '''def _output_arrays(net: Network, z: list, q: list, e: list) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Pack completed records, retaining the schema when the first output is not due."""
    if not z:
        # The wrapper uses ungated pools, links and flooded blocks. Each
        # element returns its public unknowns followed by stored volume.
        width = sum(2 + len(pool[1]) for pool in net.pools) + 2 * len(net.links)
        width += sum(1 + len(block[5]) for block in net.flooded)
        return np.empty((0, net.nodes)), np.empty((0, len(net.channels), 2)), np.empty((0, width))
    return np.array(z), np.array(q).reshape(len(q), len(net.channels), 2), np.array(e)


'''
EDITS = (
    ("def simulate(net: Network,", PACK + "def simulate(net: Network,"),
    (
        "    out = np.array(z), np.array(q).reshape(len(q), -1, 2), np.array(e)",
        "    out = _output_arrays(net, z, q, e)",
    ),
    (
        "    return np.array(zs), np.array(qs).reshape(n, -1, 2), np.array(es), pts",
        "    return (*_output_arrays(net, zs, qs, es), pts)",
    ),
    (
        "    ends = np.stack(ends, axis=1)  # (records, channels, 3)",
        "    ends = np.stack(ends, axis=1) if ends else np.empty((len(flat), 0, 3), dtype=flat.dtype)",
    ),
)


def revised(text):
    for old, new in EDITS:
        assert text.count(old) == 1
        text = text.replace(old, new)
    return text


def wrapper(folder, name, body):
    """Load the isolated module without replacing any installed modules."""
    target = folder / (name + ".py")
    if target.exists():
        assert target.read_text() == body
    else:
        with target.open("x") as dst:
            dst.write(body)
    spec = importlib.util.spec_from_file_location(name, target)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def check(left, right):
    assert len(left) == len(right) == 98
    passing = 0
    for a, b in zip(left, right, strict=True):
        assert all(
            a[k] == b[k]
            for k in ("site", "steps", "every", "points", "native", "shape")
        )
        if a["status"] == "exception":
            assert b["status"] == "pass"
            assert (
                "cannot reshape" in a["error"]
                or "need at least one array" in a["error"]
            )
            passing += 1
        else:
            # Hash includes all bytes, shapes, dtype and point and block series.
            assert a == b
    assert passing == 37


AFTER = "3a1c1310a9dc58043ba18c9b5c24b655c303801f87feb9502719b174536042e4"


def baseline(file):
    """Accept only either exact preserved source. The installed package is never edited."""
    source = file.read_text()
    if sha(file) == AFTER:
        for old, new in reversed(EDITS):
            assert source.count(new) == 1
            source = source.replace(new, old)
    if hashlib.sha256(source.encode()).hexdigest() != BEFORE:
        raise ValueError("Provide the recorded original or candidate wrapper source")
    assert hashlib.sha256(revised(source).encode()).hexdigest() == AFTER
    return source


def run(path, source_file=ACTUAL):
    if not __debug__:
        raise RuntimeError("Assertions required")
    path = path.resolve()
    assert path.is_dir() and not path.is_relative_to(ROOT)
    archive = HERE / "before.json"
    assert (
        sha(archive)
        == "179a3f15930a042f45b92fb31e8f29f4a27991c9e2d676232ac4f8f8c76b5b2e"
    )
    before = json.loads(archive.read_bytes())
    unchanged = sha(ACTUAL)
    source = baseline(source_file)
    checkout = wrapper(path, "tested_before", source)
    assert collect(checkout) == before
    proposed = wrapper(path, "tested_after", revised(source))
    after = collect(proposed)
    check(before["cases"], after["cases"])
    # No-channel callers may pass zero, one or many records, also in float32.
    for dtype in [np.float32, np.float64]:
        for n in [0, 1, 5]:
            p = proposed.points_from(np.empty((n, 0), dtype=dtype), [])
            assert p.area.shape == (n, 0, 2) and p.volume.shape == (n, 0)
            assert p.area.dtype == p.volume.dtype == dtype
    assert sha(ACTUAL) == unchanged
    after["baseline"] = sha(archive)
    after["candidate_source"] = hashlib.sha256(revised(source).encode()).hexdigest()
    after["no_channel_dtype_checks"] = 6
    summary(after)
    save(after, HERE / "after.json")
    print("verified source and unchanged public outputs", after["candidate_source"])


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else ACTUAL)
