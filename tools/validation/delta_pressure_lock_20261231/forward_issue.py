"""Freeze a future-only comparison before any matching outcome is accessed."""
from __future__ import annotations

import argparse
from email.utils import parsedate_to_datetime
from pathlib import Path
import time

import numpy as np

from pilot_input import DAY, FLOOR, HERE, MODELS, PREVIOUS, REQUEST, RUN_AT, TAG, plans, save, sf
from atmosphere import cycle, earlier_series, issue_forecasts, lookback
from candidate import Evidence, References, apply
from hindcast_data import STEP


def prepare(root, model, created):
    folder = root/"issue"
    file = folder/"issue-inputs.json"
    registry = sf.read(file)
    urls = {TAG+"-"+fmt: url for fmt, url in plans()}
    sf.require(set(urls) == set(registry), "missing file")
    for k, row in registry.items():
        clock = int(parsedate_to_datetime(row["server_date"]).timestamp())
        sf.require(row["url"] == urls[k] and row["sha256"] == sf.digest(folder/k) and
                   row["requested"] <= row["received"] <= created and
                   abs(clock-row["received"]) < 120, "receipt clock")
    series, history = earlier_series(folder, TAG, registry)
    sf.require(max(series[0]) <= REQUEST and max(series[1]) <= REQUEST, "input leaks")
    selected = next(t for t in range(REQUEST, FLOOR-1, -3600) if t in series[0] and t in series[1])
    end = selected + 14*DAY
    short = tuple({t: v for t, v in r.items() if t <= selected} for r in series[:2]) + (series[2],)
    past = lookback(short, "MRZ", selected, end)
    pressure, info = cycle(folder, registry, "MRZ", TAG, selected, end, model)
    sf.require(pressure is not None and info["initialized"] == RUN_AT, "run availability")
    values, support = issue_forecasts(past, pressure, "MRZ")
    sf.require(values is not None, "pressure or tide history")
    expected = References("MRZ", "9415102", "NAVD88", "hPa", model)
    payload = Evidence(expected, selected, RUN_AT, info["km"], tuple(r["received"] for r in registry.values()),
                       sf.digest(file), np.arange(selected-7*DAY, selected+1, STEP), past[1],
                       np.arange(selected, end+1, 3600), pressure[::4])
    return selected, end, expected, payload, values, dict(coverage=history, run=info, support=support)


def freeze(root):
    sf.environment()
    created = int(time.time())
    locked = dict(software={}, trials={}, created=created, source=sf.digest(root/"issue/issue-inputs.json"))
    for path in (HERE/"pilot_input.py", HERE/"candidate.py", HERE/"forward_issue.py",
                 PREVIOUS/"atmosphere.py", PREVIOUS/"initialized.py"):
        locked["software"][path.name] = sf.digest(path)
    out = root/"sealed"
    out.mkdir(exist_ok=False)
    for model in MODELS:
        issue, end, expected, payload, values, checks = prepare(root, model, created)
        candidate, status = apply(values["control"], issue, created, expected, payload, enabled=True, floor=0.)
        sf.require(status == "applied", "guard failed "+status)
        np.testing.assert_allclose(candidate, values["direct"], atol=1e-12, rtol=0)
        path = out/(model+".npz")
        np.savez_compressed(path, **dict(values, direct=candidate))
        locked["trials"][model] = dict(checks, cutoff=issue, end=end, status=status, sha256=sf.digest(path))
    at = int(time.time())
    locked.update(sealed=at, first=(at//STEP + 1)*STEP, first_pressure=(at//1800+1)*1800)
    save(out/"future-lock.json", locked)
    print(locked["sealed"], locked["first"], locked["first_pressure"], sf.digest(out/"future-lock.json"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    freeze(**vars(p.parse_args()))
