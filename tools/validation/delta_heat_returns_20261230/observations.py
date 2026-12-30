"""Measurements of the source and channels. No replay inputs change here."""

import json
import re
import sys
from collections import Counter
from contextlib import closing
from pathlib import Path

import numpy as np
from cohorts import KEYS, ORIGINAL, SOURCE, STATIONS, connect, cross, data, load

HERE = Path(__file__).resolve().parent
MAPS = HERE.parent / "delta_turner_maps_20261230"
sys.path.insert(0, str(MAPS))
from components import SITES, read, screen


def direct_support(cfg, g, q, sites):
    tc = cfg["temperature"]
    rules = tc["inflows"]["drainage"]
    names = [s for s in g.qext_names if any(re.fullmatch(p, s) for p in rules)]
    assert len(names) == len(set(names))
    v = np.maximum(q[:, [g.qext_names.index(k) for k in names]].astype(float), 0).sum(axis=0) * 300
    # No station is admitted from a near match. Any candidate stops this audit for review.
    aliases = {v.casefold() for _, v, _ in sites}
    exact = sorted(k for k in names if k.casefold() in aliases)
    possible = sorted(
        v for _, v, _ in sites if re.search("drain|dicu|return|outfall|bc_15[01]", v, re.IGNORECASE)
    )
    linked = [r for r in tc["water"] if r["name"] == "drainage" or r["name"] in names]
    assert not linked and not exact and not possible
    return {
        "patterns": rules,
        "ports": len(names),
        "active": int(sum(v > 0)),
        "volume": float(sum(v)),
        "linked": linked,
        "identifier": exact,
        "possible": possible,
        "matched_m3": 0.0,
        "declared": sorted(b["name"] for b in tc["water"]),
        "outlet_thermometers": sum(c.get("channel") is None for c in cfg["temp_checks"]),
    }


def rating(model, obs, last):
    good = np.isfinite(model + obs)
    x, y = model[good], obs[good]
    r = {"n": len(x), "slots": len(good)}
    if len(x) < 48:
        return r
    d = x - y
    r.update(
        sim=float(x.mean()),
        obs=float(y.mean()),
        bias=float(d.mean()),
        rmse=float(np.sqrt(np.mean(d * d))),
        direction=float(np.mean(np.sign(y) == np.sign(x))),
        gross_obs=float(abs(y).mean()),
        gross_sim=float(abs(x).mean()),
        hold=None if last is None else float(np.sqrt(np.mean((last - y) ** 2))),
    )
    return r


def departure(y, split):
    k = round(split * 4) - 1
    assert k >= 96 and k + 96 <= len(y)
    le = y[k - 96 : k]
    ri = y[k : k + 96]
    a, b = int(np.isfinite(le).sum()), int(np.isfinite(ri).sum())
    r = {"earlier_n": a, "later_n": b}
    if min(a, b) >= 48:
        r.update(
            earlier=float(np.nanmean(le)),
            later=float(np.nanmean(ri)),
            difference=float(np.nanmean(ri) - np.nanmean(le)),
        )
    return r


def score(x, y, last, split):
    result = {"hold": last, "flow": {}}
    k = round(split * 4) - 1
    for name, r in {
        "all": slice(None),
        "week1": slice(None, 672),
        "week2": slice(672, None),
        "before": slice(k - 96, k),
        "after": slice(k, k + 96),
    }.items():
        result["flow"][name] = rating(x[r], y[r], last and last["value"])
    return result


def latest(db, site, issue):
    t = issue + 900 * np.arange(-95, 1)
    y, _ = data(db, site, "discharge", t)
    if not np.isfinite(y).any():
        return None
    j = np.flatnonzero(np.isfinite(y))[-1]
    return {"value": float(y[j]), "age_h": float((issue - t[j]) / 3600.0)}


def analyze(day, w, x, db, observed, sites):
    rec = load(ORIGINAL)["sjr"][day]
    case, *_ = cross.prepare(day, w, x)
    _, water, cfg, desc, g, h, _, clock = case
    u = rec["issue"]
    end = u + int(rec["hours"] * 3600)
    assert water == rec["water"] and u == desc["issue"]
    t = np.arange(u + 900, end + 1, 900)
    ix = np.searchsorted(clock, t)
    np.testing.assert_array_equal(clock[ix], t)
    rates = h.qext[ix[0] - 2 : ix[-1] + 1]
    ports = direct_support(cfg, g, rates, sites)
    dr = load(ORIGINAL)["drainage"][day]
    assert abs(ports["volume"] / dr["volume_m3"] - 1) < 1.0e-8 and dr["ports"] == ports["ports"]
    info = {"issue": u, "water": water, "hours": rec["hours"]}
    portals = {**info, **ports}
    assert [row for row in cfg["live"] if row.get("site") == SOURCE and row.get("parameter") == "discharge"]
    q = rates[:, g.qext_names.index("vernalis")].astype(float)
    assert abs(np.maximum(q, 0).sum() * 300 / rec["volume_m3"] - 1) < 1.0e-8
    source, support = data(db, SOURCE, "discharge", t)
    result = {**info, "Vernalis": score(q[2::3], source, latest(db, SOURCE, u), 192), "support": support}
    result["Vernalis"]["volume_m3"] = rec["volume_m3"]
    rows, receipts = read(x / "turner", day)
    assert all(observed["receipts"][k] == v for k, v in receipts.items())
    matched, _ = screen(rows, t)
    result["sites"] = {}
    for site in (*STATIONS, "HOL"):
        s = next(z for z in cfg["temp_checks"] if z["site"] == site)
        code, feet = SITES[site]
        assert code == s["channel"] and feet == s["distance"]
        k = g.channel_ids.index(code)
        f = feet * 0.3048 / g.net.length[k]
        assert 0 <= f <= 1
        a, b = h.flow[ix, k, :].astype(float).T
        model = a + f * (b - a)
        obs = matched[site, 20]
        split = rec["stations"][site]["first"] if day == "10-18" and site in STATIONS else 192.0
        r = score(model, obs, latest(db, site, u), split)
        r.update(split=split, channel=code)
        for field in ("water_temperature", "specific_conductance"):
            y, av = data(db, site, field, t)
            r[field] = {**av, **departure(y, split)}
        result["sites"][site] = r
    return portals, result


def main(w, x, ref, out):
    portal, flow = {}, {}
    observed = load(MAPS / "flow.json")
    with closing(connect(ref)) as db:
        series = list(db.execute("select source,site,unit from series where parameter='water_temperature'"))
        census = dict(Counter(f"{a} {u}" for a, _, u in series))
        for d in KEYS:
            portal[d], flow[d] = analyze(d, w, x, db, observed, series)
            print(d, portal[d]["active"], flow[d]["Vernalis"]["flow"]["all"], flush=True)
    for label, rows in [("ports", {"inventory": census, "cases": portal}), ("discharge", flow)]:
        (out / (label + ".json")).write_text(json.dumps(rows, allow_nan=False, indent=2) + "\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
