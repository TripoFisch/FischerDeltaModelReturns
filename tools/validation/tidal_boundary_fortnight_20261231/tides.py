"""Independent boundary-only replay of the available pre-start level series."""
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import sys
import tomllib

import numpy as np
from fdmr_runner import baselines

DAY, HR = 86400, 3600
LUNAR = 2*12.4206012*HR
ROOT = Path(__file__).resolve().parents[3]


def basis(seconds, shallow):
    design = baselines.harmonics(seconds)
    if shallow:
        m, s = baselines.TIDE_FREQUENCIES[:2]
        phases = np.outer(seconds, [2*m, m+s])
        design = np.column_stack([design, np.sin(phases), np.cos(phases)])
    return design


def fit(t, y, start, target, shallow):
    if np.max(t) > start:
        raise ValueError("Post-start levels")
    x = basis(t-start, shallow)
    beta, _, rank, singular = np.linalg.lstsq(x, y, rcond=None)
    if rank < x.shape[1] or singular[-1] < singular[0]*1e-6:
        raise ValueError("Unresolved harmonic basis")
    return basis(target-start, shallow) @ beta


def sample(db, src, site, param, start):
    t, y = [], []
    for clock, v in db.execute(
        "SELECT t,value FROM series s JOIN obs o ON s.id=o.series_id WHERE source=? AND site=? "
        "AND parameter=? AND t>=? AND t<=? AND value IS NOT NULL ORDER BY t",
        (src, site, param, start-30*DAY, start+14*DAY+HR)):
        if np.isfinite(v):
            t.append(clock)
            y.append(v)
    if np.any(np.diff(t)<=0):
        raise ValueError("Nonunique times")
    return np.array(t, dtype=int), np.array(y)


def forecasts(t, y, start, target, astro):
    if len(t)<2 or t[0]>start-13.5*DAY or t[-1]<start-HR:
        return None
    if t[-1]>start or np.any(target<=start):
        raise ValueError("Wrong side of issue")
    prior = t>start-14*DAY
    if len(set(t[prior]//HR))<252 or np.max(np.diff(t[t>start-2*DAY]))>6*HR:
        return None
    z = dict(hold=np.full(len(target), y[-1]))
    for name, period in [("solar", DAY), ("lunar", LUNAR)]:
        z[name] = np.interp(start-((start-target)%period), t, y)
    for shallow in [False, True]:
        z["shallow" if shallow else "four"] = fit(t, y, start, target, shallow)
    if astro is not None:
        a, h = astro
        if not len(a) or a[0]>t[prior][0] or a[-1]<target[-1] or np.max(np.diff(a[a>start-14*DAY]))>HR:
            return None
        old = np.interp(t[prior], a, h)
        delta = y[prior]-old
        recent = np.mean(delta[t[prior]>start-DAY])
        typical = np.mean(delta)
        tide = np.interp(target, a, h)
        z["astronomy"] = tide+recent
        z["relax"] = tide+typical+(recent-typical)*np.exp(-(target-start)/LUNAR)
    return z


def metrics(d):
    return dict(n=int(len(d)), rmse=float(np.sqrt(np.mean(d**2))), bias=float(np.mean(d)))


def evaluate(db, src, site, start):
    t, y = sample(db, src, site, "water_level", start)
    prior = t<=start
    future = (t>start) & (t<=start+14*DAY)
    target = t[future]
    late = target>start+2*DAY
    if len(set(target[late]//HR))<216:
        return dict(skip="future")
    astro = sample(db, src, site, "tide_prediction", start) if src=="noaa-tides" else None
    predictions = forecasts(t[prior], y[prior], start, target, astro)
    if predictions is None:
        return dict(skip="inputs")
    out = {}
    for block, keep in [("first",~late),("extended",late)]:
        if not keep.any():
            return dict(skip="early")
        out[block] = {k:metrics((v-y[future])[keep]) for k,v in predictions.items()}
    return out


def run(store):
    results = {}
    with closing(sqlite3.connect(store.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        for p in sorted((ROOT/"regions").glob("*/tidal.toml")):
            cfg = tomllib.loads(p.read_text())
            region = results[p.parent.name] = {}
            for node in cfg["junctions"]:
                s = node.get("stage")
                if not s or s["site"] in region:
                    continue
                group = region[s["site"]] = {}
                for day in (11,14,17):
                    cutoff = int(datetime(2026,12,day,tzinfo=timezone.utc).timestamp())
                    group[str(day)] = evaluate(db, s["source"], s["site"], cutoff)
    return results


def summary(values):
    for region, sites in values.items():
        print(region)
        for site, starts in sites.items():
            cases = [r["extended"] for r in starts.values() if "extended" in r]
            if not cases:
                print(site, [r.get("skip") for r in starts.values()])
                continue
            errors = {m:float(np.sqrt(np.mean([r[m]["rmse"]**2 for r in cases]))) for m in cases[0]}
            best = min(errors[x] for x in ("hold","solar","lunar"))
            print(site,len(cases),round(best,3), *(round(v,3) for k,v in list(errors.items())[3:]))


if __name__ == "__main__":
    x = run(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(x, indent=2, allow_nan=False)+"\n")
    summary(x)
