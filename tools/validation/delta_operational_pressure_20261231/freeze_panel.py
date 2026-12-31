"""Seal controls and two fixed hypotheses before requesting later gauges."""
from __future__ import annotations

import argparse
from pathlib import Path
import time

import numpy as np

from pressure_messages import DATES, SITES, TIMES, digest, epoch, require, write
from pressure_guard import Control, HOURS, SECONDS, response
from records import one_cycle, past
from forward import fit

ARMS = ("tide", "direct", "lag6")


def contrast(p):
    """At least one complete forecast 24-hour pressure change in 72 h."""
    window = np.asarray(p, dtype=float)[:25]
    require(HOURS[24] == 72 and np.all(np.diff(HOURS[:25]) == 3), "native hours")
    if len(window) != 25 or not np.isfinite(window).all():
        return "unsupported"
    return "rapid" if np.abs(window[8:]-window[:-8]).max() >= 8 else "other"


def forecast(base, day, site, weather, *, release=None):
    t = epoch(day)+43200
    y, p, tide, meta = past(base, day, site)
    info = dict(station=SITES[site][0], receipts=meta["receipts"],
                gauge_received=meta["last"], pressure_distance_km=weather.distance_km,
                weather_sha=weather.source_digest, weather_received=weather.received,
                latest_modification=weather.modified, forecast_class=contrast(weather.hpa))
    if not (meta["level_hours"] >= .8 and meta["cutoff_level"] and meta["astronomy"]):
        return None, dict(info, status="level support")
    wave, offset, coeff = fit(y, tide, 7)
    base_level = wave[len(y)-1+4*HOURS]+offset
    signed = base_level+(y[-1]-base_level[0])*np.maximum(0., 1.-HOURS/24.)
    require(abs(signed[0]-y[-1]) < 1e-12, "stage continuity")
    control = Control(site, SITES[site][0], t, tuple(t+SECONDS), "m",
                      "CDEC gage height" if site == "MRZ" else "MLLW",
                      tuple(signed.tolist()), tuple(p.tolist()), meta["last"], t, meta["digest"])
    # A retrospectively downloaded input cannot take the issued path.
    historical = release is None
    if historical:
        live_y, live = response(control, weather, enabled=True, release=t+3600)
        require(live_y is control.y and live.startswith("unsupported"), "late delivery guard")
    accepted = "historical" if historical else "ready"
    arms = {"tide": signed}
    for tag, lag in (("direct", False), ("lag6", True)):
        series, status = response(control, weather, enabled=True, release=release, retrospective=historical, lag=lag)
        if status != accepted:
            require(series is control.y, "unsupported did not retain the control")
            return None, dict(info, status=status)
        arms[tag] = np.asarray(series)
    clipped = {k: int(np.sum(v < 0)) if site == "MRZ" else 0 for k,v in arms.items()}
    if site == "MRZ":
        arms = {k: np.maximum(v, 0.) for k,v in arms.items()}
    require(all(abs(x[0]-y[-1]) < 1e-12 for x in arms.values()), "cutoff changed")
    arrays = dict(valid=t+SECONDS, hpa=np.array(weather.hpa), pressure_observed_now=p[-1],
                  **arms)
    return arrays, dict(info, status=accepted, clipped=clipped, tide_fit=coeff)


def seal(base, dest):
    require(not (base/"targets").exists(), "do not refit after verification")
    require(not dest.exists(), "fresh lock required")
    summary = {}
    # First validate all weather bundles before creating a single locked file.
    bundles = {(d,s): one_cycle(base,d,s) for d in DATES for s in SITES}
    dest.mkdir(parents=True)
    for day in DATES:
        summary[day] = {}
        for site, (station, *_) in SITES.items():
            arrays, report = forecast(base, day, site, bundles[day,site])
            if arrays:
                path = dest/f"{day}-{station}.npz"
                with path.open("xb") as stream:
                    np.savez_compressed(stream, **arrays)
                report.update(file=path.name, sha256=digest(path.read_bytes()))
            summary[day][site] = report
    proof = dict(sealed=int(time.time()), records=summary, leads=TIMES, arms=ARMS)
    write(dest/"panel-lock.json", proof)
    print("sealed", digest((dest/"panel-lock.json").read_bytes()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("dest", type=Path)
    seal(**vars(parser.parse_args()))
