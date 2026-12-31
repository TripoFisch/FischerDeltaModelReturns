"""Create every trial from past observations and known astronomical tides."""
from __future__ import annotations

import argparse
from pathlib import Path
import time

import numpy as np

from marine import GAUGES, save
from hindcast_data import BARRIER, HERE, PER_DAY, STEP, cases, hourly, panel, past, sf
from fdmr_runner import delta

RHO = 1025.
GRAVITY = 9.80665
ARMS = ("long", "relax", "pressure")


def fit(y, tide, days):
    values = [float(z) if np.isfinite(z) else None for z in y]
    i = len(y) - 1
    begin = i - days * PER_DAY
    shift, scale, offset = delta.fit_tide(values[begin:], tide[begin:i+1].tolist(), STEP)
    wave = np.array(delta.shifted(tide.tolist(), shift), dtype=float) * scale
    return wave, float(offset), dict(shift=shift, scale=scale, offset=offset)


def forecast(y, p, tide, hours, martinez):
    n = hours * 4
    i = len(y)-1
    sf.require(i == 28 * PER_DAY and p.shape == y.shape and np.isfinite(y[-1]), "cutoff")
    wave, offset, small = fit(y, tide, 7)
    long_wave, long_offset, large = fit(y, tide, 28)
    take = slice(i, i+n+1)
    short = wave[take] + offset
    long = long_wave[take] + long_offset
    sf.require(np.isfinite(short).all() and np.isfinite(long).all(), "forecast extent")
    h = np.arange(n+1) / 4.
    decay = np.exp(-h / 48.)
    blend = np.maximum(0, 1 - h / 24.)
    sf.require(delta.BLEND == PER_DAY, "blend clock")

    def joined(regular):
        return (regular + (y[-1]-regular[0])*blend)[1:]

    # Preserve the original floor in the actual Martinez control. Signed
    # levels are the reference for MLLW comparisons at companion sites.
    def floor(level):
        return np.maximum(level, 0) if martinez else level

    signed = joined(short)
    measured = y.tolist()
    original, _ = delta.extend(measured, (wave + offset).tolist(), i, i+n+1, delta.BLEND)
    clipped = np.maximum(signed, 0)
    np.testing.assert_allclose(original[i+1:], clipped, atol=1e-12, rtol=0)
    anomalies = y - wave[:i+1]
    outer = float(np.nanmean(anomalies))
    recent = float(np.nanmean(anomalies[-100:]))
    relaxed = wave[take] + outer + (recent - outer) * decay
    values = dict(control=floor(signed), signed=signed, clipped=clipped, hold=np.full(n, y[-1]),
                  long=floor(joined(long)), relax=floor(joined(relaxed)))
    spec = dict(short=small, long=large, recent=recent, baseline=outer, pressure=False,
                pressure28=hourly(p), pressure7=hourly(p[-7*PER_DAY-1:]), clipped=int(np.sum(signed < 0)))
    if np.isfinite(p[-1]) and min(spec["pressure28"], spec["pressure7"]) >= .8:
        p_bar = np.nanmean(p)
        inverse = -100 * (p-p_bar) / (RHO * GRAVITY)
        bias = np.nanmean(inverse[-7*PER_DAY - 1:])
        correction = (inverse[-1] * decay - bias) * (1 - blend)
        values["pressure"] = floor(signed + correction[1:])
        spec.update(pressure=True, pressure_ref_hpa=float(p_bar), ib_issue_m=float(inverse[-1]),
                    ib_week_m=float(bias))
    return values, spec


def seal(store, folder, barrier, out):
    sf.environment()
    out.mkdir(exist_ok=False)
    software = {name: sf.digest(HERE / name) for name in ("marine.py", "hindcast_data.py", "forward.py")}
    inputs = dict(source=sf.digest(HERE / "noaa.json"), boundary=sf.digest(BARRIER / "forcing-lock.json"),
                  weather=sf.digest(Path(delta.__file__)), software=software, cases={}, sites={})
    sf.require(inputs["weather"] == sf.read(BARRIER / "study.json")["lineage"]["code"], "Delta recipe")
    for site in GAUGES:
        series, receipt = panel(store, folder, site)
        inputs["sites"][site] = receipt
        for key, issue, end in cases():
            y, p, tide = past(series, site, issue, end)
            look = dict(month=hourly(y), week=hourly(y[-7*PER_DAY-1:]), recent=hourly(y[-101:]),
                        cutoff=bool(np.isfinite(y[-1])))
            token = key + "-" + GAUGES[site]
            rec = inputs["cases"][token] = dict(site=site, issue=issue, end=end, key=key, look=look)
            if not look["cutoff"] or min(look["month"], look["week"], look["recent"]) < .80:
                rec["skipped"] = "insufficient history"
                continue
            values, settings = forecast(y, p, tide, (end-issue)//3600, site == "MRZ")
            if site == "MRZ" and key == "nov19":
                old = barrier / "clocks" / "nov19.npz"
                sf.require(sf.digest(old) == sf.read(BARRIER/"forcing-lock.json")["runs"][key]["sha256"],
                           "historical source")
                with np.load(old) as z:
                    delta_ft = float(abs(values["control"]/sf.FOOT - z["MRZ_dss"]).max())
                sf.require(delta_ft < .0001, "could not reproduce original")
                settings.update(original_max_ft=delta_ft)
            file = out / (token + ".npz")
            np.savez_compressed(file, **values)
            rec.update(sha256=sf.digest(file), forecast=settings)
        print(site, len(inputs["cases"]), flush=True)
    save(out / "predictions.json", dict(inputs, sealed=int(time.time())))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("store", "folder", "barrier", "out"):
        p.add_argument(name, type=Path)
    seal(**vars(p.parse_args()))
