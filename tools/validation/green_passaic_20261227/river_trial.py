"""Check the registered river forecast comparisons without reading any live data."""

import bisect
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
from statistics import median

from intake_rivers import DAY, FIELD, H, SITES, STEP, save, valid

HERE = Path(__file__).resolve().parent
BANDS = ((1, 1), (2, 5), (6, 10), (11, 14))
KCFS = 1000 * 0.3048**3
INPUTS = {"AUBW1": ("HAHW1", 10), "LTFN4": ("CAMN4", 11), "PINN4": ("CAMN4", 5)}
SCHEDULE = [h * H for h in range(48)] + [h * H for h in range(48, 361, 6)]


def read(path):
    return json.loads(path.read_bytes())


def fixed_pairs():
    path = HERE / "pairs.json"
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == "76c8a31955bc5d29ec0649c2630c44fceddb26017b51a4330bc88b0b96823017"
    )
    records = read(path)
    frozen = read(FIELD / "trials.json")
    for lid, q in records.items():
        site, region, role = SITES[lid]
        assert q["station"] == "USGS " + site and q["units"] == "m3/s" and role == "target"
        assert q["cutoff"] == frozen["end"]
        reach = {"ny-harbor": "passaic", "puget-sound": "green"}[region]
        refs = frozen["regions"][region]["sites"][f"{reach}/usgs/{site}"]
        for saved, current in zip(refs, q["starts"], strict=True):
            assert all(saved[k] == current[k] for k in ["issue", "published", "history"])
            p = saved["published"]
            assert current["origin"] <= p
            assert all(
                p < t <= p + 14 * DAY and p < u <= q["cutoff"] and abs(t - u) <= 1800
                for t, u, _, _ in current["pairs"]
            )
            for (lo, hi), band in zip(BANDS, saved["bands"], strict=True):
                group = [r for r in current["pairs"] if (lo - 1) * DAY < r[0] - p <= hi * DAY]
                assert len(group) == band["n"]
                for k in ("held", "published"):
                    errors = [(r[2] if k == "published" else current["held"]) - r[3] for r in group]
                    assert math.isclose(math.fsum(e * e for e in errors), band["squares"][k], rel_tol=1e-10)
    assert set(records) == set(INPUTS)
    return records


def curve(lid, start, age, sources, forecasts):
    (row,) = [x for x in sources["sites"][lid]["starts"] if x["issue"] == start["issue"]]
    assert row["origin"] == start["origin"] and row["published"] == start["published"]
    ref = row["age_checks"][str(age)]
    if not ref or not ref["valid"]:
        return None, []
    issue = ref["issued"]
    assert age * H <= row["origin"] - issue <= DAY
    (pts,) = [x["kcfs"] for x in forecasts[lid] if x["issued"] == issue]
    assert valid(pts, issue) and len(pts) == ref["n"] and pts[-1][0] == ref["last"]
    return issue, pts


def sample(pts, target, hold=False):
    if not pts or (not hold and not pts[0][0] <= target <= pts[-1][0]):
        return None
    j = bisect.bisect_left(pts, target, key=lambda point: point[0])
    if j == 0:
        return KCFS * pts[0][1]
    if j == len(pts):
        return KCFS * pts[-1][1]
    t, a = pts[j - 1]
    _, b = pts[j]
    return KCFS * (a + (b - a) * (target - t) / STEP)


def trial(start, pts, lag, target):
    """Only the upstream curve and pre-existing downstream reading are inputs."""
    if not pts:
        return start["held"]
    change = sample(pts, target - lag, True) - sample(pts, start["origin"] - lag, True)
    return max(0.0, start["held"] + change)


def errors(start, lid, age, sources, forecasts):
    issued, official = curve(lid, start, age, sources, forecasts)
    origin = start["origin"]
    upstream, hours = INPUTS[lid]
    lag = hours * H
    made, driver = curve(upstream, start, age, sources, forecasts)
    assert trial(start, driver, lag, origin) == start["held"]
    last = driver[-1][0] + lag if driver else None
    meta = dict(
        issue=start["issue"],
        publication=start["published"],
        origin=origin,
        official_issue=issued,
        age_hours=(origin - issued) / H if issued else None,
        official_end=official[-1][0] if official else None,
        upstream=upstream,
        driver_issue=made,
        final_arrival=last,
        arrival_hours=(last - start["published"]) / H if last else None,
    )
    rows = []
    for t, observed, model, y in start["pairs"]:
        external = sample(official, t)
        alternative = trial(start, driver, lag, t)
        own = dict(model=model - y, held=start["held"] - y, trial=alternative - y)
        if external is not None:
            own["official"] = external - y
        native = external is not None and any(t == pt[0] for pt in official)
        rows.append(
            dict(
                start=start["issue"],
                day=1 + (t - start["published"] - 1) // DAY,
                native=native,
                exact=native and issued == start["issue"],
                observed=observed,
                arrival=bool(last and t <= last),
                errors=own,
            )
        )
    return meta, rows


def rmse(values):
    return math.sqrt(math.fsum(v * v for v in values) / len(values))


def stats(rows, keys):
    item = dict(n=len(rows), starts=len({r["start"] for r in rows}))
    if not rows:
        return item
    for key in keys:
        v = [r["errors"][key] for r in rows]
        magnitudes = sorted(map(abs, v))
        by_start = defaultdict(list)
        for r in rows:
            by_start[r["start"]].append(r["errors"][key])
        distribution = [rmse(vals) for vals in by_start.values()]
        item[key] = dict(
            rmse=rmse(v),
            bias=math.fsum(v) / len(v),
            median_abs=median(magnitudes),
            p90_abs=magnitudes[math.ceil(0.90 * len(v)) - 1],
            start_rmse=[min(distribution), median(distribution), max(distribution)],
        )
    return item


def windows(rows, keys, daily=True):
    out = dict(
        all=stats(rows, keys), bands=[stats([r for r in rows if a <= r["day"] <= b], keys) for a, b in BANDS]
    )
    if daily:
        out["daily"] = [stats([r for r in rows if r["day"] == d], keys) for d in range(1, 15)]
    return out


def replay(rows, starts, daily=True):
    keys = ["model", "held", "trial"]
    result = windows(rows, keys, daily)
    result["through"] = stats([r for r in rows if r["arrival"]], keys)
    result["later"] = stats([r for r in rows if not r["arrival"]], keys)
    support = True
    for start in starts:
        for lo, hi in BANDS:
            scheduled = sum(
                (lo - 1) * DAY < start["issue"] + lead - start["publication"] <= hi * DAY for lead in SCHEDULE
            )
            covered = sum(r["start"] == start["issue"] and lo <= r["day"] <= hi for r in rows)
            if not start["driver_issue"] or not scheduled or covered < math.ceil(0.5 * scheduled):
                support = False

    def better(test, factor):
        return test["n"] > 0 and test["trial"]["rmse"] <= factor * min(
            test[k]["rmse"] for k in ["model", "held"]
        )

    result.update(
        support=support,
        arrival_gain=better(result["through"], 0.95),
        safe_bands=all(better(b, 1.05) for b in result["bands"]),
    )
    result["passes"] = support and result["arrival_gain"] and result["safe_bands"]
    return result


def evaluate():
    sources = read(HERE / "inventory.json")
    drivers = read(HERE / "forecasts.json")
    report = {"bands": BANDS, "sites": {}}
    for lid, q in fixed_pairs().items():
        site = report["sites"][lid] = {}
        for age in [1, 6]:
            sample_starts = [errors(s, lid, age, sources, drivers) for s in q["starts"]]
            starts, groups = zip(*sample_starts, strict=True)
            rows = [r for group in groups for r in group]
            compare = ["model", "held", "official"]
            common = [r for r in rows if "official" in r["errors"]]
            native = [r for r in common if r["native"]]
            chunks = [(0, 1), (1, 2)] if lid == "AUBW1" else [(0, 2), (2, 4)]
            checks = [replay([r for g in groups[a:b] for r in g], starts[a:b], False) for a, b in chunks]
            site[str(age)] = dict(
                clocks=list(starts),
                exact=sum(r["exact"] for r in rows),
                overlap=windows(common, compare),
                native=windows(native, compare),
                replay=replay(rows, starts),
                split=checks,
                passes=all(c["passes"] for c in checks),
            )
    report["passaic_pass"] = all(
        check["passes"] for s in ["PINN4", "LTFN4"] for check in report["sites"][s].values()
    )
    report["green_pass"] = all(check["passes"] for check in report["sites"]["AUBW1"].values())
    return json.loads(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    report = evaluate()
    save(HERE / "results.json", report)
    print("Passaic", report["passaic_pass"], "Green", report["green_pass"])
    for lid, site in report["sites"].items():
        for age, x in site.items():
            print(lid, age, "exact", x["exact"], "passes", x["passes"])
            for part, r in [
                ("matched", x["overlap"]["all"]),
                ("native", x["native"]["all"]),
                ("all", x["replay"]["all"]),
                ("arrive", x["replay"]["through"]),
                ("after", x["replay"]["later"]),
            ]:
                print(
                    part,
                    r["n"],
                    *[round(r[k]["rmse"], 3) for k in ("model", "held", "official", "trial") if k in r],
                )
