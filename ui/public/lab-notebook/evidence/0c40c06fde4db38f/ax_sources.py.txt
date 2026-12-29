"""Reopen the exact field and aerial observations from the two earlier studies."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from id_location import signed
from id_sections import singleton
from id_sources import archive, previous
from im_dates import flight_hashes
from im_geometry import CASES, axes, length, line, mapping
from im_lock import complete as frozen
from im_masks import THRESHOLDS, Grid, image_for, quality, wet
from im_sources import CRS, MAP, point
from im_sources import read as aerial
from pyproj import Transformer
from sv_measure import STARTS

HERE = Path(__file__).resolve().parent
VAL = HERE.parent
IM = VAL / "bay_survey_aerial_20261229"
ID = VAL / "bay_survey_identity_20261229"
SV = VAL / "bay_channel_surveys_20261229"
TO_WGS84 = Transformer.from_crs(CRS, 4326, always_xy=True)
BASES = ("registered", "projected", "guarded")


def save(name, content):
    (HERE / (name + ".json")).write_text(
        json.dumps(content, indent=1, allow_nan=False, default=lambda x: x.tolist())
        + "\n"
    )


def read(name):
    return previous(name, HERE)


def now():
    return datetime.now(UTC).isoformat()


def inputs():
    frozen()
    pre = aerial("pre")
    raw = aerial("chosen")["imagery"]
    flights = flight_hashes()
    assert flights == aerial("flight")["files"]
    combined = pre["inputs"] | raw | flights
    assert len(combined) == 160
    return combined


def sites():
    return {key: CASES[key] for key in mapping()}


def anchors():
    return aerial("anchors")["records"]


def base_of(row, method):
    old = row["registered_m"]
    alt = row["closest_m"]
    if method == "registered":
        return old
    if method == "projected":
        return alt
    if method == "guarded":
        return alt if abs(alt - old) > 100 and row["transverse_m"] < 100 else old
    raise ValueError(method)


def survey_rows(key):
    return [v for v in archive()[key] if signed(v.v) is not None]


def positive(key, year):
    return [
        v
        for v in singleton(archive()[key])
        if v.v.valid and STARTS[year] <= v.t < STARTS[year + 1]
    ]


def xy(k, s):
    p = np.asarray([line(k).point_at(float(v)) for v in np.atleast_1d(s)])
    return np.column_stack(MAP.transform(p[:, 0].tolist(), p[:, 1].tolist()))


def grid_xy(key):
    return np.array(MAP.transform(*point(key)))


def vector(k, s, span=20.0):
    s = np.atleast_1d(s)
    t = xy(k, np.minimum(length(k), s + span)) - xy(k, np.maximum(0.0, s - span))
    h = np.linalg.norm(t, axis=1)
    assert np.all(h > 0.0)
    return t / h[:, None]


def normal(k, s):
    tx, ty = vector(k, s).T
    return np.column_stack([-ty, tx])


def station_set(k):
    return [key for key, row in mapping().items() if row["reach"] == k]


def frames():
    return {row["reach"]: CASES[key] for key, row in mapping().items()}


class Water(Grid):
    def __init__(self, a, t, threshold):
        valid, qa = quality(a)
        assert qa["usable"]
        self.mask, _ = wet(a, valid, t.a, threshold)
        super().__init__(self.mask, t)

    def indices(self, points):
        x, y = np.moveaxis(points, -1, 0)
        i, j = (~self.t) * (x, y)
        valid = (i >= 0) & (i < self.width) & (j >= 0) & (j < self.height)
        return (
            j.astype(int).clip(0, self.height - 1),
            i.astype(int).clip(0, self.width - 1),
            valid,
        )

    def contains(self, points):
        row, col, ok = self.indices(points)
        return self.mask[row, col] & ok, ok

    def distance(self, points):
        _, _, ok = self.indices(points)
        result = np.full(ok.shape, np.nan)
        assert self.water is not None
        result[ok] = self.water.query(points[ok], workers=1)[0]
        return result


def waters(frame, year):
    a, t = image_for(frame, year)
    return {h: Water(a, t, h) for h in THRESHOLDS}


def endpoints(frame):
    r = aerial("registry")["grids"][frame]["bounds"]
    return np.array(r[:2]), np.array(r[2:])


def summary(distances):
    d = np.array(distances)
    d = d[np.isfinite(d)]
    if not len(d):
        return {"n": 0}
    return {
        "n": len(d),
        "p50": np.median(d),
        "p90": np.quantile(d, 0.9),
        "mean": np.mean(d),
        "within": [int(np.sum(d <= v)) for v in (5.0, 15.0, 30.0)],
        "percent": [100.0 * np.mean(d <= v) for v in (5.0, 15.0, 30.0)],
    }


def combine(parts):
    good = [v for v in parts if v["n"]]
    return {
        "groups": len(good),
        "n": sum(q["n"] for q in good),
        **(
            {
                m: np.mean([q[m] for q in good], axis=0)
                for m in ("p50", "p90", "mean", "percent")
            }
            if good
            else {}
        ),
    }


def inventory():
    registry = {}
    for tag, row in anchors().items():
        k = row["reach"]
        g = next(g for g in axes()[k][0] if g.site == row["gauge"])
        registry[tag] = {
            "identity": row["field"],
            "type": g.role,
            "source": g.source,
            "proxy": g.source != "usgs" or g.site != row["field"],
            "imagery": CASES.get(row["field"]),
        }
    save(
        "inputs",
        {
            "original": inputs(),
            "connections": registry,
            "frames": frames(),
            "missing": aerial("anchors")["summary"]["unsupported"],
            "unsupported": sorted(set(CASES) - set(sites())),
        },
    )


if __name__ == "__main__":
    inventory()
