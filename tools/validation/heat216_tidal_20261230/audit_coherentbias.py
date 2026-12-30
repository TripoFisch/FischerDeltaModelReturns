"""Compare concurrent residuals. The subtraction is strictly retrospective."""

import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import GROUPS, REACH
from records import ROOT, finish, load

SOURCE = load(ROOT / "phaseproof.json")
EARLY = {"cdec:" + k for k in GROUPS["earlier"]["sites"]}
EXTRA = {"cdec:" + k for k in GROUPS["additional"]["sites"]}


def partition(blocks):
    ss = sum(v * v for b in blocks for v in b)
    common = sum(len(b) * statistics.fmean(b) ** 2 for b in blocks)
    varied = sum((v - statistics.fmean(b)) ** 2 for b in blocks for v in b)
    assert abs(ss - common - varied) < 1e-8
    return {
        "total": ss,
        "same": common,
        "between": varied,
        "portion": common / ss if ss else None,
    }


def paired(values):
    if not values:
        return None
    a, b = zip(*values, strict=True)
    before = math.sqrt(statistics.fmean(x * x for x in a))
    after = math.sqrt(statistics.fmean((x - y) ** 2 for x, y in values))
    return {
        "n": len(a),
        "observed_rmse": before,
        "diagnostic_residual_rmse": after,
        "correlation": statistics.correlation(a, b)
        if len(set(a)) > 1 and len(set(b)) > 1
        else None,
        "same_sign": sum(x * y > 0 for x, y in values) / len(a),
    }


def summarize(blocks, gauge_set):
    rows = []
    omissions = {s: [] for s in sorted(gauge_set)}
    for local, donor in blocks:
        for drop, bucket in [(None, rows), *omissions.items()]:
            sites = [w for s, w in donor.items() if s != drop]
            if len(sites) >= 3:
                bucket.extend((value, statistics.fmean(sites)) for value in local)
    result = paired(rows)
    if result is None:
        return None
    result["component"] = partition([v for v, q in blocks if len(q) >= 3])
    result["omissions"] = {s: v for s, z in omissions.items() if (v := paired(z))}
    return result


def analyze(raw, group, method):
    stations = EARLY if group == "earlier" else EXTRA
    references = EXTRA if group == "earlier" else EARLY
    all_days = []
    launches = {}
    for d, q in raw["issues"].items():
        if group == "new":
            stations = REACH["issues"][d]["new"].keys()
        days = []
        for index in range(1, 15):
            values = {
                s: r["days"][str(index)][method + 1]
                for s, r in q["stations"].items()
                if str(index) in r["days"]
            }
            local = [v for s, v in values.items() if s in stations]
            donor = {s: v for s, v in values.items() if s in references}
            if local:
                days.append((local, donor))
        all_days.extend(days)
        view = summarize(days, references)
        if view:
            view.pop("omissions")
        launches[d] = view
    result = summarize(all_days, references)
    result["total_site_days"] = sum(len(v) for v, q in all_days)
    result["launches"] = launches
    return result


def inspect(folder):
    raw = load(folder / "coherentbias.json")
    assert raw["methods"] == ["channel", "rolling", "physical"]
    assert (
        raw["archive"] == SOURCE["archive"]
        and raw["issues"].keys() == SOURCE["issues"].keys()
    )
    for d, q in raw["issues"].items():
        ref = SOURCE["issues"][d]
        assert (
            q["stations"].keys() == ref["sites"].keys()
            and q["issue"] == ref["issue"]
            and q["receipt"] == ref["receipt"]
        )
        for s, p in q["stations"].items():
            row = ref["sites"][s]["0"]["scores"]["all"]
            assert p["n"] == sum(v[0] for v in p["days"].values()) == row[0]
            for j, k in enumerate(raw["methods"]):
                assert abs(p["rmse"][j] - row[SOURCE["methods"].index(k) + 1]) < 1e-8
    return {
        g: {m: analyze(raw, g, i) for i, m in enumerate(raw["methods"])}
        for g in ("earlier", "additional", "new")
    }


if __name__ == "__main__":
    finish("coherentbias", inspect)
