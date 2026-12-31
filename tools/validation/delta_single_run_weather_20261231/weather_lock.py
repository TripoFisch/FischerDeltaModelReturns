"""Freeze the initialized-runs pressure transform before reading its outcomes."""
from __future__ import annotations

import argparse
from pathlib import Path
import time

import numpy as np

from initialized import GAUGES, HERE, PRIOR, MODELS, cases, earlier, requests, sf
from marine import save
from hindcast_data import panel
from skill import verify
from atmosphere import cycle, earlier_series, issue_forecasts, lookback


def runset(store, prior, raw, registry):
    for key, issue, end in earlier():
        series, receipt = earlier_series(raw, key, registry)
        yield key, issue, end, "MRZ", series, receipt
    source = sf.read(PRIOR / "predictions.json")
    for site in GAUGES:
        series, receipt = panel(store, prior / "noaa", site)
        sf.require(source["sites"][site] == receipt, "changed support")
        for key, issue, end in cases():
            yield key, issue, end, site, series, None


def seal(store, prior, raw, out):
    sf.environment()
    out.mkdir(exist_ok=False)
    historical = sf.read(PRIOR / "predictions.json")
    source = sf.read(HERE / "sources.json")
    sf.require({k: v["url"] for k, v in source.items()} == {k: u for k, p, u in requests()}, "changed URLs")
    software = {k: sf.digest(HERE/k) for k in ("initialized.py", "atmosphere.py", "weather_lock.py")}
    study = dict(source=sf.digest(HERE/"sources.json"), control=sf.digest(PRIOR/"predictions.json"),
                 software=software, year={}, issues={})
    for key, issue, end, site, series, meta in runset(store, prior, raw, source):
        token = key+"-"+GAUGES[site]
        now = lookback(series, site, issue, end)
        previous = None
        if key.startswith("year"):
            study["year"][key] = meta
        elif "skipped" not in historical["cases"][token]:
            previous = verify(historical, token, prior/"sealed")
        for model in MODELS:
            if key+"-"+model not in source:
                continue
            name = token+"-"+model
            p, info = cycle(raw, source, site, key, issue, end, model)
            record = study["issues"][name] = dict(key=key, site=site, model=model, issue=issue, end=end, run=info)
            if p is None:
                record["skipped"] = "weather coverage"
                continue
            if key in sf.CASES or key.startswith("early"):
                if previous is None:
                    record["skipped"] = "original station coverage"
                    continue
            estimates, fit = issue_forecasts(now, p, site)
            record["support"] = fit
            if estimates is None:
                record["skipped"] = "lookback"
                continue
            if previous is not None:
                np.testing.assert_allclose(estimates["control"], previous["control"], atol=1e-12, rtol=0)
                if "pressure" in previous:
                    estimates["decay"] = previous["pressure"]
            file = out / (name+".npz")
            np.savez_compressed(file, **estimates)
            record["sha256"] = sf.digest(file)
    save(out/"weather-lock.json", dict(study, sealed=int(time.time())))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("store", "prior", "raw", "out"):
        p.add_argument(name, type=Path)
    seal(**vars(p.parse_args()))
