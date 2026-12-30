"""Frozen thermometer support and scoring for retrospective uncertainty studies."""

import json
from pathlib import Path
import sqlite3

import numpy as np
from agreement import apply
import interval as old

BANDS = old.BANDS
KEYS = old.KEYS
SITES = old.SITES
TARGETS = KEYS[3:]
HERE = Path(__file__).resolve().parent
PREVIOUS = old.HERE / "interval.json"


def west(site):
    assert site in SITES
    return site in ("MAL", "RVB", "BDL")


def attach(root, db, rows):
    """Rebuild the signed forecast error independently before examining its tails."""
    for key in KEYS:
        subset = [r for r in rows if r["key"] == key]
        issue = subset[0]["origin"]
        end = subset[0]["end"]
        t = np.arange(issue + old.DT, end + old.DT, old.DT)
        with (
            np.load(root / "switch" / (key + ".npz")) as a,
            np.load(root / "travelsky" / (key + ".npz")) as b,
        ):
            for j, site in enumerate(SITES):
                use = [r for r in subset if r["site"] == site]
                if not use:
                    continue
                raw = old.readings(db, site, issue - 25 * old.HOUR + 1, issue)
                assert max(raw) <= issue
                past = {stamp: v[0] for stamp, v in raw.items()}
                y = b["eligible"][: len(t), j].astype(float)
                base = a["base"][: len(t), j].astype(float)
                held, model, anchor, shifted, _ = old.forecast(
                    raw, issue, y, np.zeros_like(y)
                ).T
                estimate = apply(
                    issue,
                    t - issue,
                    past,
                    held[0],
                    model,
                    anchor[0],
                    shifted,
                    replay=(key, root, j, base),
                )[0]["discount"]
                target = old.readings(db, site, issue + 1, end)
                for r in use:
                    ix = np.searchsorted(t, r["time"])
                    obs = np.array([target[s][0] for s in r["time"]])
                    r["residual"] = {}
                    for k, v in (
                        ("previous", estimate),
                        ("base", base),
                        ("hold", held),
                    ):
                        diff = obs - v[ix]
                        np.testing.assert_array_equal(abs(diff), r[k])
                        r["residual"][k] = diff
                    r["future"] = {
                        "thermal": base,
                        "travel": model,
                        "estimate": estimate,
                        "held": held,
                    }
                    r["prior"] = np.array([past[s] for s in sorted(past)])


def load(root, archive):
    old.inputs(root)
    assert old.digest(archive) == old.ARCHIVE
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        rows = old.gather(root, db)
        assert old.analyze(rows) == json.loads(PREVIOUS.read_bytes())
        attach(root, db, rows)
    finally:
        db.close()
    return rows


def earlier(rows, r):
    prior = [p for p in rows if p["end"] < r["origin"] and p["band"] == r["band"]]
    assert {p["key"] for p in prior} == set(KEYS[: KEYS.index(r["key"])])
    assert all(p["time"][-1] <= p["end"] < r["origin"] for p in prior)
    return prior


def limits(r):
    """The two operational comparators and the earlier common band."""
    return {
        m: float(np.quantile(np.concatenate([p[m] for p in r]), 0.8, method="higher"))
        for m in ("previous", "base", "hold")
    }


def observed(r, radii):
    scores = {}
    for k, rad in radii.items():
        assert np.isfinite(rad).all() and np.min(rad) >= 0
        diff = r["residual"][k if k in ("base", "hold") else "previous"]
        scores[k] = np.column_stack(
            (old.measure(abs(diff), rad), diff < -rad, diff > rad)
        )
    return dict(site=r["site"], key=r["key"], band=r["band"], scores=scores)


def stats(calls):
    out = {}
    for k in calls[0]["scores"]:
        values = np.vstack([v["scores"][k] for v in calls])
        a, b, c, d, e = values.T
        assert (a + d + e == 1.0).all()
        out[k] = dict(
            n=len(a),
            coverage=a.mean(),
            width=b.mean(),
            score=c.mean(),
            colder=int(d.sum()),
            warmer=int(e.sum()),
        )
    return out


def report(calls, audit):
    def split(field, keys):
        return {k: stats([r for r in calls if r[field] == k]) for k in keys}

    all_scores = stats(calls)
    dates = split("key", TARGETS)
    sites = split("site", SITES)
    leads = split("band", BANDS)
    omit = {}
    for field, items in (("site", SITES), ("key", TARGETS)):
        for item in items:
            a = stats([r for r in calls if r[field] != item])
            omit[item] = {k: v["score"] - a["previous"]["score"] for k, v in a.items()}
    passed = {}
    for k, row in all_scores.items():
        passed[k] = bool(
            all(0.70 <= x[k]["coverage"] <= 0.90 for x in leads.values())
            and min(x[k]["coverage"] for x in sites.values()) >= 0.60
            and all(
                row[m] < all_scores[v][m]
                for m in ("score", "width")
                for v in ("hold", "base")
            )
            and row["score"] < all_scores["previous"]["score"]
            and min(x[k]["coverage"] for x in dates.values())
            >= min(x["previous"]["coverage"] for x in dates.values())
        )
    ref = json.loads(PREVIOUS.read_bytes())
    for name, table in [
        ("overall", all_scores),
        ("dates", dates),
        ("sites", sites),
        ("leads", leads),
    ]:
        for label in [None] if name == "overall" else table:
            for k in ("previous", "base", "hold"):
                oldrow = ref[name][k] if label is None else ref[name][label][k]
                check = table[k] if label is None else table[label][k]
                assert all(
                    check[m] == oldrow[m] for m in ("coverage", "score", "width", "n")
                )
    return dict(
        overall=all_scores,
        dates=dates,
        sites=sites,
        leads=leads,
        omit_score_delta=omit,
        passed=passed,
        availability=ref["audit"],
        audit=audit,
    )


def output(result):
    print(json.dumps(result, indent=2, allow_nan=False))
