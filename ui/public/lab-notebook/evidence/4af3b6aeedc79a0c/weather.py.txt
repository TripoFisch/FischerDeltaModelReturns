"""Vector interpolation and carrier handoff, limited to the exact GFS window."""
from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path

import numpy as np

from gfs import HOUR, STEP, digest, require


class WindGrid:
    """Regular latitude/longitude grid of instantaneous east/north winds."""
    def __init__(self, archive, *, first=None):
        archive = Path(archive)
        ledger = json.loads((archive/"wind.json").read_bytes())
        source = archive/"wind.npz"
        require(ledger["fields"] == digest(source.read_bytes()), "changed wind")
        require(ledger["code"] == digest(Path(__file__).with_name("gfs.py").read_bytes()),
                "changed wind decoder")
        require(ledger["unit"] == "m/s" and ledger["components"] == ["east", "north"],
                "invalid components")
        self.origin = ledger["origin"]
        self.issue = ledger["issue"]
        require(first is None or self.origin == first, "wrong launch")
        require(self.issue <= ledger["saved_at"] < self.origin, "late collection")
        with np.load(source, allow_pickle=False) as archive_data:
            self.knots = archive_data["t"]
            self.x = archive_data["lon"]
            self.y = archive_data["lat"]
            self.values = archive_data["uv"]
        np.testing.assert_array_equal(self.knots, self.origin + np.arange(0, 337, STEP)*HOUR)
        require(np.all(np.diff(self.x) == .25) and np.all(np.diff(self.y) == -.25), "wrong grid")
        require(self.values.shape == (len(self.knots), len(self.y), len(self.x), 2)
                and np.isfinite(self.values).all(), "missing wind")
        for t, source in zip(self.knots, ledger["sources"], strict=True):
            require(source["t"] == t == self.issue+source["lead"]*HOUR, "time mismatch")
            for k in ("index", "pair"):
                require(self.issue <= source[k]["modified"] <= source[k]["fetched"] <= ledger["saved_at"],
                        "incorrect wind timestamp")
        self.ledger = ledger

    def points(self, longitude, latitude, times):
        knots = self.spatial(longitude, latitude)
        position = (np.asarray(times) - self.origin)/(STEP*HOUR)
        require(((position >= 0) & (position <= len(self.knots)-1)).all(), "outside forecast")
        i = np.minimum(np.floor(position).astype(int), len(self.knots)-2)
        fraction = (position-i)[:, None, None]
        return (1.-fraction)*knots[i] + fraction*knots[i+1]

    def spatial(self, longitude, latitude):
        x = (np.asarray(longitude, float) % 360.-self.x[0])*4
        y = (self.y[0]-np.asarray(latitude, float))*4
        require(x.ndim == y.ndim == 1 and x.shape == y.shape and
                ((x >= 0) & (x <= len(self.x)-1) & (y >= 0) & (y <= len(self.y)-1)).all(),
                "unsupported coordinates")
        i = np.minimum(np.floor(x).astype(int), len(self.x)-2)
        j = np.minimum(np.floor(y).astype(int), len(self.y)-2)
        w, v = (x-i)[None, :, None], (y-j)[None, :, None]
        return ((1-v)*((1-w)*self.values[:, j, i] + w*self.values[:, j, i+1]) +
                v*((1-w)*self.values[:, j+1, i] + w*self.values[:, j+1, i+1]))


def original(reach, times):
    """The source manifest, rather than a repeated value test, fixes the cut."""
    end = int(datetime.fromisoformat(reach.entry["extension_from"].replace("Z", "+00:00")).timestamp())-HOUR
    rows = {}
    accept = set(times.tolist())
    for (kind, _), day in reach.days.items():
        if kind != "wind" or not accept.intersection(day.layout.times):
            continue
        raw = day.path.read_bytes()
        for i, t in enumerate(day.layout.times):
            if t not in accept:
                continue
            vector = day.layout.frame(raw, i)
            require(t not in rows, "duplicated time")
            rows[t] = np.column_stack([vector[k].ravel() for k in ("wind_u", "wind_v")]).astype(float)
    indices = np.flatnonzero(times == end)
    require(len(indices) == 1 and 0 <= indices[0] < len(times)-1, "invalid handoff")
    index = int(indices[0])
    require(all(t in rows for t in times[:index+1]), "missing native input")
    require(all(np.isfinite(v).all() for v in rows.values()), "invalid published wind")
    native = np.stack([rows[t] for t in times[:index+1]])
    held = [rows[t] for t in times[index+1:] if t in rows]
    require(not held or len(held) == len(times)-index-1, "partial support")
    change = float(np.max(np.abs(np.stack(held)-native[-1]))) if held else None
    require(change is None or change < .001, "genuine nonconstant continuation, do not replace")
    return index, native, change


def tails(index, native, predicted):
    """Direct interpolation or a transient vector bias anchored at the last native sample."""
    require(native.shape == predicted[:index+1].shape, "grid mismatch")
    require(np.isfinite(predicted).all() and np.isfinite(native).all(), "invalid field")
    direct = predicted[index+1:]
    decay = np.exp(-np.arange(1, 1+len(direct))/STEP)
    local = direct + decay[:, None, None]*(native[-1]-predicted[index])
    return dict(direct=direct, bridge=local)
