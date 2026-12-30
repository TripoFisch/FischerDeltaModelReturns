"""Observed thermal boundaries and daily water-label diagnostics, never new forcing."""

import json
from pathlib import Path
import sqlite3
import sys

import numpy as np
from fdmr_runner import delta
from memory import REF, oq, readings, digest, ARCHIVE
from replay import SEPTEMBER
from clock_scores import KEYS, SITES, DT, HOUR, metric, HERE
from sky import CONTROL
from bands import daily
from change import forecast
from agreement import apply
from parcels import verify

METHODS = ("base", "hold", "eligible", "discount")


def forcing(key, work, root):
    if key == "09-18":
        target = root / "season" / key / oq.INPUT
        stamp = json.loads(SEPTEMBER.read_bytes())["input_sha256"]
    else:
        target = (work if key == "11-19" else work / key) / "wired" / oq.INPUT
        stamp = json.loads(REF.read_bytes())[key]["checks"]["operated_quality"][
            "inputs_sha256"
        ]
    assert digest(target) == stamp
    return json.loads(target.read_bytes())


def boundary(db, source, data, origin, end):
    n = source["name"]
    assert source["source"] == "cdec" and source["parameter"] == "water_temperature"
    series = readings(db, source["site"], origin + 1, end)
    times = np.array(sorted(series), dtype=int)
    out = dict(site=source["site"], n=len(times), score=None)
    if len(times) < 48:
        return out
    assert (
        data["step"] == DT
        and data["issue"] == origin
        and np.all((times - data["start"]) % DT == 0)
    )
    index = (times - data["start"]) // DT
    supplied = np.asarray(data["temperature"][n], dtype=float)
    assert index.min() >= 0 and index.max() < len(supplied)
    error = supplied[index] - np.array([series[t][0] for t in times])
    out.update(
        score=metric(error), distinct_assumed=int(np.unique(supplied[index]).size)
    )
    out["weeks"] = [
        metric(error[mask]) if mask.sum() >= 48 else None
        for mask in (times <= origin + 168 * HOUR, times > origin + 168 * HOUR)
    ]
    return out


def local(key, site, root, db, origin, end, results):
    j = SITES.index(site)
    with (
        np.load(root / "travelsky" / (key + ".npz")) as v,
        np.load(root / "tags" / (key + ".npz")) as u,
    ):
        assert tuple(v["sites"]) == tuple(u["sites"]) == tuple(SITES)
        np.testing.assert_array_equal(u["times"], v["times"])
        n = (end - origin) // DT
        t = v["times"][:n]
        assert t[-1] == end
        y = v["eligible"][:n, j].astype(float)
        base = u["control"][:n, j]
        prior = readings(db, site, origin - 25 * HOUR + 1, origin)
        h, model, anchor, shifted, _ = forecast(prior, origin, y, np.zeros(n)).T
        arms, _ = apply(
            origin,
            t - origin,
            {s: r[0] for s, r in prior.items()},
            h[0],
            model,
            anchor[0],
            shifted,
            replay=(key, root, j, base),
        )
        pred = dict(base=base, hold=h, eligible=y, discount=arms["discount"])
        obs = readings(db, site, origin + 1, end)
        target = np.array(sorted(obs))
        ix = np.searchsorted(t, target)
        np.testing.assert_array_equal(t[ix], target)
        observed = np.array([obs[s][0] for s in target])
        for m, x in pred.items():
            score = metric(x[ix] - observed)
            for field, value in score.items():
                np.testing.assert_allclose(
                    value, results[m][field], atol=1.0e-10, rtol=0
                )
        table = np.column_stack(
            (
                u["initial"][ix, j],
                u["other"][ix, j],
                *[pred[m][ix] - observed for m in METHODS],
            )
        )
        return [
            dict(
                key=key,
                site=site,
                day=day,
                hours=nh,
                quarters=nq,
                old=float(a[0]),
                other=float(a[1]),
                errors=dict(zip(METHODS, a[2:].tolist())),
            )
            for day, nh, nq, a in daily(target - origin, table)
        ]


def group(rows):
    out = dict(
        days=len(rows),
        starts=len(set(r["key"] for r in rows)),
        sites=len(set(r["site"] for r in rows)),
    )
    if rows:
        for m in METHODS:
            out[m] = metric(np.array([r["errors"][m] for r in rows]))
        out["opposite"] = sum(
            r["errors"]["discount"] * r["errors"]["base"] < 0 for r in rows
        )
        out["extra_squared_C2"] = float(
            sum(r["errors"]["discount"] ** 2 - r["errors"]["base"] ** 2 for r in rows)
        )
    return out


def compare(rows):
    return dict(
        exposed=group([r for r in rows if r["other"] >= 0.5]),
        rest=group([r for r in rows if r["other"] < 0.5]),
    )


def report(work, root, archive):
    verify(root)
    assert digest(archive) == ARCHIVE
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    cases = json.loads(CONTROL.read_bytes())["issues"]
    controls = json.loads((HERE / "agreement.json").read_bytes())["records"]
    config = delta.load(Path("regions/sf-bay-delta"))["temperature"]["water"]
    rows = []
    boundaries = {}
    crossing = {}
    for key in KEYS:
        data = forcing(key, work, root)
        origin = cases[key]["meta"]["issue"]
        end = origin + int(cases[key]["meta"]["supported_h"] * HOUR)
        boundaries[key] = {
            s["name"]: boundary(db, s, data, origin, end) for s in config
        }
        crossing[key] = {}
        for site, results in controls[key]["all"].items():
            series = local(key, site, root, db, origin, end, results)
            rows.extend(series)
            crossing[key][site] = next(
                (r["day"] for r in series if r["old"] < 0.5), None
            )
    db.close()
    assert len(rows) == 514 and sum(r["hours"] for r in rows) == 12233
    target = [r for r in rows if r["key"] == "09-18" and r["site"] == "RVB"]
    cut = crossing["09-18"]["RVB"]
    timing = dict(
        before=group([r for r in target if cut is None or r["day"] < cut]),
        after=group([r for r in target if cut is not None and r["day"] >= cut]),
    )
    return dict(
        boundaries=boundaries,
        crossing=crossing,
        all=compare(rows),
        without_rvb=compare([r for r in rows if r["site"] != "RVB"]),
        omitted={key: compare([r for r in rows if r["key"] != key]) for key in KEYS},
        september=timing,
        daily=rows,
    )


if __name__ == "__main__":
    print(json.dumps(report(*map(Path, sys.argv[1:])), indent=2, allow_nan=False))
