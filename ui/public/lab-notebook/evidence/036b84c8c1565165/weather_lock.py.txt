"""Check archived forecasts, then compare independently held air observations."""

import os
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from aircells import (
    ARCHIVE,
    CONFIG,
    SEASON,
    archive,
    connect,
    curves,
    fingerprint,
    local,
    stamp,
    verify,
)
from records import ROOT, load

FROZEN = load(ROOT / "aircells.json")
SCRATCH = Path(os.environ["K"])


@dataclass(frozen=True)
class Weather:
    origin: int
    t: np.ndarray
    hours: np.ndarray
    past: np.ndarray
    cycle: np.ndarray
    cells: np.ndarray
    east: np.ndarray
    forecast: dict

    @property
    def regional(self):
        return self.cells.mean(axis=1)

    def join(self, y):
        return y + (self.past[-1] - y[0]) * np.maximum(1 - self.hours / 24, 0)


def source(day):
    issue, t, curveset = curves(day)
    b = FROZEN[day]
    assert issue == b["issue"] and fingerprint(curveset) == b["prediction"]
    keep = t <= issue + 3600 * (332 if day == "11-19" else 334)
    assert keep.sum() == b["times"] and np.all(keep[: keep.sum()])
    t = t[keep]
    base = {k: v[keep] for k, v in curveset.items()}
    base["pair"] = 0.5 * (base["regional"] + base["difference"])
    past = local(day)
    cycle = past.reshape(7, 96).mean(axis=0)[((t - issue) // 900 - 1) % 96]
    w = Weather(
        issue,
        t,
        (t - issue) / 3600,
        past,
        cycle,
        base["site"][:, :3],
        archive(day)["alpha"][keep],
        base,
    )
    assert w.east.shape == t.shape and np.all(np.diff(t) == 10800)
    np.testing.assert_allclose(
        w.join(w.regional), base["regional"][:, 0], rtol=0, atol=1e-10
    )
    return w


def air_cases(day, fn):
    w = source(day)
    proposed = fn(w)
    full = w.forecast.copy()
    for k, x in proposed.items():
        assert k not in full and x.shape == w.t.shape and np.isfinite(x).all()
        full[k] = np.tile(x[:, None], (1, 4))
    return w, full


def run(study, fn):
    db = Path(os.environ["REF"])
    assert stamp(db) == ARCHIVE and stamp(CONFIG) == SEASON["config_sha256"]
    # Produce all trajectories before access to verification observations.
    forecast = {d: air_cases(d, fn) for d in FROZEN}
    result = {}
    with closing(connect(db)) as conn:
        for day, (w, fc) in forecast.items():
            trial = verify(day, (w.origin, w.t, fc), conn)
            assert trial["source"] == FROZEN[day]["source"]
            assert trial["times"] == FROZEN[day]["times"]
            for width, row in trial["match"].items():
                old = FROZEN[day]["match"][width]
                for tag in ("bands", "days"):
                    assert row[tag].keys() == old[tag].keys()
                    for slot, vals in old[tag].items():
                        assert {k: row[tag][slot][k] for k in vals} == vals
            result[day] = trial
    import json

    (SCRATCH / (study + ".json")).write_text(
        json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n"
    )
