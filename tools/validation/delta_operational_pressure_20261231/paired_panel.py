"""Assess only immutable pre-target forecasts, using shared native instants."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from freeze_panel import ARMS, contrast
from pressure_messages import DATES, HERE, SITES, TIMES, digest, epoch, read, require, write
from pressure_guard import HOURS, SECONDS
from records import targets
from test_pressure import checks
from tidefit import fit

H = HOURS[1:]
W = np.diff(HOURS)


def rms(delta, weights):
    return float(np.sqrt(np.average(delta**2, weights=weights)))


def measure(obs, arms, mask, *, spacing=0):
    weights = W if not spacing else np.full_like(W, spacing)
    if spacing:
        mask = mask & (H % spacing == 0)
    hits = mask & np.isfinite(obs)
    n = int(hits.sum())
    count = int(weights[hits].sum())
    total = int(weights[mask].sum())
    valid = count >= total*.8 and n >= (6 if total == 24 else 24)
    out = dict(n=n, hours=count, total=total, ok=valid)
    if not valid:
        return out
    for key, values in arms.items():
        d = 100*(values[hits]-obs[hits])
        w = weights[hits]
        mu = float(np.average(d, weights=w))
        out[key] = dict(rms_cm=rms(d,w), bias_cm=mu, centred_cm=rms(d-mu,w))
        require(abs(out[key]["rms_cm"]**2-mu**2-out[key]["centred_cm"]**2) < 1.e-8, "error budget")
    return out


def tides(obs, arms):
    # Four constituents with a constant and a slope, as in the earlier
    # timing test. Use the original mixed clock. S2 is at Nyquist on the
    # six-hour-only sensitivity, so it is never inferred from those points.
    ids = H*4-1
    snapshots = {}
    for key, values in dict(observed=obs, **arms).items():
        a = np.full(1344, np.nan)
        a[ids] = values
        snapshots[key] = a
    result = fit(ids[np.isfinite(obs)], snapshots, .03048)
    if result["status"] == "ok":
        data = result["estimates"]
        for tag in ARMS:
            data[tag]["amplitude_error_cm"] = 100*(data[tag]["amplitude"]-data["observed"]["amplitude"])
    return result


def verify(base, day, site, row, sealed):
    src = base/"sealed"/row["file"]
    require(src.name == f"{day}-{SITES[site][0]}.npz" and digest(src.read_bytes()) == row["sha256"],
            "forecast digest")
    obs, p, support = targets(base, day, site, sealed)
    with np.load(src, allow_pickle=False) as frozen:
        require(np.array_equal(frozen["valid"], epoch(day)+43200+SECONDS), "issue clock")
        arms = {key:frozen[key][1:] for key in ARMS}
        require(all(np.isfinite(x).all() for x in arms.values()), "finite forecasts")
        issued = frozen["hpa"]
        require(row["forecast_class"] == contrast(issued), "forecast class")
        realized = contrast(np.r_[frozen["pressure_observed_now"], p])
    valid = np.isfinite(p)
    p_error = rms(issued[1:][valid]-p[valid],W[valid]) if valid.any() else None
    out = dict(date=day, site=site, forecast=row["forecast_class"], observed=realized,
               target_hash=support["digest"], received=support["first"],
               pressure_rms_hpa=p_error, pressure_matches=int(valid.sum()))
    periods = {"first24": H<=24, "week1": H<=168, "week2": H>168, "full": H<=336}
    for label, mask in periods.items():
        out[label] = measure(obs, arms, mask)
    out["six"] = measure(obs, arms, H<=336, spacing=6)
    if out["full"]["ok"]:
        out["shape"] = tides(obs, arms)
    return out


def avg(values):
    return float(np.mean(values)) if values else None


def pair(rows, period):
    used = [x for x in rows if x[period]["ok"]]
    n = len(used)
    report = dict(starts=n, hours=sum(r[period]["hours"] for r in used),
                  readings=sum(r[period]["n"] for r in used))
    if not n:
        return report
    ctrl = np.array([r[period]["tide"]["rms_cm"] for r in used])
    for key in ARMS:
        errors = [r[period][key] for r in used]
        y = np.array([e["rms_cm"] for e in errors])
        delta = y-ctrl
        worst = int(np.argmax(delta))
        report[key] = dict(rms_cm=float(y.mean()), mean_abs_bias_cm=avg([abs(e["bias_cm"]) for e in errors]),
                           centred_cm=avg([e["centred_cm"] for e in errors]),
                           better=int((delta<0).sum()), harm_5=int((y>1.05*ctrl).sum()),
                           gain_pct=float(100*(1.-y.mean()/ctrl.mean())),
                           worst_date=used[worst]["date"], worst_harm_cm=float(delta[worst]))
    return report


def phase(rows):
    fits = [r["shape"]["estimates"] for r in rows if r.get("shape",{}).get("status") == "ok"]
    out = dict(starts=len(fits))
    for key in ARMS:
        a = [r[key]["amplitude_error_cm"] for r in fits]
        t = [r[key]["error_min"] for r in fits]
        out[key] = dict(amplitude_cm=avg(a), abs_amplitude_cm=avg(list(map(abs,a))),
                        timing_min=avg(t), abs_timing_min=avg(list(map(abs,t))))
    return out


def summarize(rows):
    by = {k:pair(rows,k) for k in ("first24","week1","week2","full","six")}
    by["M2"] = phase(rows)
    for mode in ("forecast","observed"):
        by[mode] = {tag:pair([r for r in rows if r[mode]==tag], "full")
                    for tag in ("rapid","other","unsupported")}
    by["pressure_rms_hpa"] = avg([r["pressure_rms_hpa"] for r in rows if r["pressure_rms_hpa"] is not None])
    return by


def evaluate(base,dest):
    lock = read(HERE/"panel-lock.json")
    require(lock == read(base/"sealed/panel-lock.json") and lock["leads"] == TIMES, "sealed source")
    results, sites = [], {}
    for site in SITES:
        rows = []
        for day in DATES:
            row = lock["records"][day][site]
            if row["status"] == "historical":
                require(row["gauge_received"] <= lock["sealed"] and
                        row["weather_received"] <= lock["sealed"] and
                        row["latest_modification"] <= epoch(day)+43200, "source dates")
                rows.append(verify(base,day,site,row,lock["sealed"]))
        sites[site] = summarize(rows)
        results.extend(rows)
    all_gates = {key:gates(sites,key) for key in ARMS[1:]}
    write(dest, dict(rows=results, sites=sites, gates=all_gates, checks=checks(),
                     locked=digest((HERE/"panel-lock.json").read_bytes())))
    print(all_gates)


def gates(sites, key):
    def better(site):
        m = sites[site]["full"]
        return bool(m["starts"] >= 9 and m[key]["gain_pct"]>0)
    mrz = sites["MRZ"]
    n = mrz["full"]["starts"]
    early = mrz["first24"]
    core = dict(full=better("MRZ"), majority=n>=9 and 2*mrz["full"][key]["better"]>n,
                first_day=early["starts"]>=9 and early[key]["gain_pct"]>=-5,
                companions=sum(better(s) for s in ("Port Chicago","Richmond","San Francisco"))>=2)
    transfer = {s:better(s) if sites[s]["full"]["starts"]>=9 else None for s in ("Toke Point","Seattle")}
    return dict(core=core, historical=all(core.values()), transfer=transfer,
                operational=False, reason="Later gauge receipt and native samples only")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("dest", type=Path)
    evaluate(**vars(parser.parse_args()))
