"""Offline reproduction of all decisions. Requires only the standard library."""

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("FDMR_RESULTS", str(HERE / "evidence"))
sys.path[1:1] = [str(HERE.parent / x) for x in ("tenth", "ninth", "eighth", "seventh")]
from gates import OUT, read
from verdict import verify

from evaluate11 import TEN, score
from period11 import NEW, OLD
from wave_check import assess


def check_reference(group, p, old):
    key = "bed-drag-wide" if group == "nl" else "tides"
    d = read(f"{group}_{key}_{p}", TEN)
    assert dict(d, trial="current") == old, p


def traces(group, r, p, old):
    nl = group == "nl"
    stats = r["scores" if nl else "all"]
    field = "trace" if nl else "series"
    data = r[field]
    for name in set(stats) - {"gradient"}:
        assert data[name]["observed"] == old[field][name]["observed"]
        verify(data[name], stats[name])
    if nl:
        y, m = (data["lower"][k] for k in ("observed", "model"))
        for a, b, i, j, top, est in r["tides"]:
            assert max(y[a:b]) == y[i] == top and max(m[a:b]) == m[j] == est
            assert y.index(top, a, b) == i and m.index(est, a, b) == j
    else:
        assert data["first"] == old[field]["first"] and data["interval"] == 900
        if p == "flood":
            for name in ("upper", "lower"):
                for key in ("observed", "model"):
                    assert data[name][key][-480:] == r["trace"][name][key]

    def diff(k):
        return [
            a - b if a is not None and b is not None else None
            for a, b in zip(data["lower"][k], data["upper"][k], strict=True)
        ]

    verify({k: diff(k) for k in ("observed", "model")}, stats["gradient"])


def diagnostics():
    checks = {}
    for m in ["current", "span-counterflow-shift"]:
        r = read("transect_" + m + "_flood")
        assert r["index"] == list(range(9, 30)) and len(r["final"]) == 96
        assert len(r["daily"]) == 18
        out = checks[m] = []
        for i in [15, 16, 17]:
            x = [row[i - 9][9] for row in r["final"]]
            assert min(x) >= 0
            out.append(sum(a < 1 for a in x))
    assert checks["current"] == [49, 54, 24] and checks["span-counterflow-shift"] == [
        0,
        0,
        0,
    ]
    for key in read("experiments", HERE)["diagnostics"]["nl"]:
        _, p, m = key
        r = read(f"balance_{m}_{p}")
        assert abs(sum(r["stored"]) - sum(r["ports"])) < 1e-6
        assert max(r["thin"]) <= 1152 and min(r["thin"]) >= 0
        for cut in r["flux_psu_m3s"]:
            i = int(cut)
            nodes = set(range(i))
            for a, b in r["edges"]:
                if a in nodes and b >= 55:
                    nodes.add(b)
            q = r["ports"][0] + (r["ports"][2] if 55 in nodes else 0)
            assert (
                abs(q - sum(r["stored"][k] for k in nodes) - r["flux_psu_m3s"][cut])
                < 1.0e-6
            )
    return checks


def evaluate():
    manifest = read("experiments", HERE)
    result = {
        "sandy": assess(),
        "preferred": {"sandy": "unchanged"},
        "rmse_order": ["original", "previous", "candidate"],
    }
    for group, region in (("nl", "rotterdam"), ("bay", "benicia")):
        config = manifest[group]
        method = config["selection"]
        frozen = json.loads((HERE / "frozen.json").read_bytes())
        assert config["reserved"] == (group in frozen)
        reserved = NEW[group] if config["reserved"] else []
        if reserved:
            assert len(reserved) == 2 and frozen[group] == method
        assert set(config["runs"][method]) == set(OLD[group] + reserved)
        for p in OLD[group] + reserved:
            old = read(f"{group}_current_{p}")
            if p in OLD[group]:
                check_reference(group, p, old)
            for name in ("current", method):
                traces(group, read(f"{group}_{name}_{p}"), p, old)
        trials = result[group + "_trials"] = {}
        for name, names in config["runs"].items():
            if name in ("base", "current"):
                continue
            if name != method:
                assert not set(names) & set(NEW[group])
            full = set(OLD[group]) <= set(names)
            v = score(group, name, partial=not full)
            trials[name] = dict(
                full=full,
                development_periods=len(set(OLD[group]) & set(names)),
                **{k: x for k, x in v.items() if k not in ("rows", "peaks", "timing")},
            )
        dev = score(group, method)
        if not reserved:
            # No new data should be opened after a failed development test.
            assert dev["misses"] and not dev["qualified"]
            assert all(t["misses"] for t in trials.values() if t["full"])
            result[region + "_development"] = dev
            result[region] = dev
            result["preferred"][region] = "current"
            continue
        assert not dev["misses"]
        result[region + "_development"] = dev
        final = result[region] = score(group, method, extra=True)
        assert all(p in final["rows"] for p in NEW[group])
        assert final["comparisons"] == {"nl": 76, "bay": 60}[group]
        if group == "nl":
            assert final["overall"]["n"] > 217
        result["preferred"][region] = method if final["qualified"] else "current"
    result["diagnostics"] = diagnostics()
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions to verify this benchmark")
    r = evaluate()
    if "--save" in sys.argv:
        (OUT / "decisions.json").write_text(
            json.dumps(r, indent=2, allow_nan=False) + "\n", encoding="utf8"
        )
    else:
        assert read("decisions") == r
    print(r["preferred"])
