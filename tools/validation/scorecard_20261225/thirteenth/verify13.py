"""Offline reproduction of all decisions. Requires only the standard library."""

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("FDMR_RESULTS", str(HERE / "evidence"))
sys.path[1:1] = [
    str(HERE.parent / x)
    for x in ("twelfth", "eleventh", "tenth", "ninth", "eighth", "seventh")
]
from gates import OUT, read
from verdict import verify

from evaluate13 import peak_metrics, phase_pairs, score
from period13 import NEW, OLD
from shore_check import assess


def check_reference(group, p, old):
    d = read(f"{group}_current_{p}", HERE.parent / "twelfth/evidence")
    assert d == old, p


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
    from math import sqrt

    data = {}
    manifest = read("experiments", HERE)
    for method in manifest["cuts"]:
        rows = {p: read(f"cut_{method}_{p}") for p in manifest["cuts"][method]}
        summary = data[method] = {}
        for p, r in rows.items():
            for field, value in r.items():
                if field in ("boundary", "stage"):
                    continue
                for i in (0, 1):
                    assert (
                        abs(
                            value["net"][i]
                            - value["positive"][i]
                            - value["negative"][i]
                        )
                        < 1.0e-6
                    )
            ref = read(f"nl_{method}_{p}")["mean_flux"]
            actual = [q[0] for q in r["boundary"]]
            if len(actual) == 4:
                actual[0] += actual.pop()
            assert max(abs(x - y) for x, y in zip(actual, ref, strict=True)) < 1.0e-6
        for station in next(iter(rows.values()))["stage"]:
            scores = [
                v["stage"][station] for v in rows.values() if v["stage"][station]["n"]
            ]
            n = sum(a["n"] for a in scores)
            assert all(0 < a["n"] <= 1152 for a in scores)
            summary[station] = {
                "periods": len(scores),
                "n": n,
                "rmse": sqrt(sum(a["n"] * a["rmse"] ** 2 for a in scores) / n),
            }
    for _, p, m in manifest["transects"]:
        row = read(f"transect_{m}_{p}")
        assert len(row["final"]) == 96 and len(row["daily"]) == 18
        assert row["index"] == list(range(9, 30))
        if m == "current":
            assert row == read(
                "transect_current_flood", HERE.parent / "twelfth/evidence"
            )
    return data


def winter_checks():
    selected = read("frozen", HERE)["nl"]
    out = {}
    for p, z in read("regime").items():
        if p in OLD["nl"] + NEW["nl"]:
            continue
        rows = [
            read(f"winter_{method}_{p}")
            for method in ("current", "loop-mid-lower-gates", selected)
        ]
        if "missing" in z:
            assert max(z["missing"]) > 144 and all(row == z for row in rows)
            out[p] = z
            continue
        a, b, c = rows
        active = (
            z["valid"] == 288
            and z["bridge_max"] <= 554 * 0.16
            and z["deep_mean"] < 17 * 554
        )
        if not active:
            assert dict(b, trial=selected) == c
        for r in rows:
            traces("nl", r, p, a)
            assert (
                max(r["relative_error"]) < 1e-9
                and max(r["missing"]) <= 144
                and r["mixing_error"] < 1e-10
            )
            assert all(1152 * 0.9 <= v["n"] <= 1152 for v in r["scores"].values())
            phase_pairs(a["tides"], r["tides"])
        out[p] = {
            "active": active,
            "rmse": [r["scores"]["lower"]["rmse"] for r in rows],
            "peaks": [
                peak_metrics(list(zip(r["tides"], r["tides"], strict=True)))
                for r in rows
            ],
        }
    return out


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
        assert final["comparisons"] == {"nl": 76, "bay": 66}[group]
        if group == "nl":
            assert final["overall"]["n"] > 217
        result["preferred"][region] = method if final["qualified"] else "current"
    result["diagnostics"] = diagnostics()
    result["supplementary"] = winter_checks()
    h = read("head")
    assert len(h["times"]) == 73
    for k in ("current", result["rotterdam"]["method"]):
        assert len(h[k]["head"]) == 73
        assert (
            abs(
                (
                    sum(
                        (a - b) ** 2
                        for a, b in zip(
                            h["observed"]["head"], h[k]["head"], strict=True
                        )
                    )
                    / 73
                )
                ** 0.5
                - h[k]["head_rmse"]
            )
            < 1e-10
        )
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
