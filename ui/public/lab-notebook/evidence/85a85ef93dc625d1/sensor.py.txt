"""Survey fixed intake hypotheses with no fitting against water quality."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import lanes
import numpy as np
import rasterio
import replay_tide as rt
import research_start
from branch import Bank
from fdmr_plugins.dsm2 import network
from flow_truth import ROOT, TRANSFORM, channels
from shapely.geometry import Point

from resistance_hypothesis import area_at
from trial_water import HERE, save


def locations():
    old = json.loads((rt.HERE / "support.json").read_bytes())
    agency = json.loads((rt.HERE / "agency-comparison.json").read_bytes())["sites"]
    pins = {s: agency[s]["published"] for s in ("MDM", "VCU", "TSL")}
    pins.update(
        EMM=[-121.73912, 38.08406],
        RVB=[-121.68721, 38.15891],
        OBI=[-121.57210, 37.96980],
    )
    out = {}
    net = channels()
    with rasterio.open(
        "zip://" + str(ROOT / "dem.zip") + "!dem_delta_10m_20250312.tif"
    ) as dem:
        assert dem.crs.to_epsg() == 26910
        for code, loc in pins.items():
            k, r = next((int(k), r) for k, r in old.items() if r["site"] == code)
            data, line = net[k]
            row = out[code] = {
                "channel": k,
                "name": code if code == "VCU" else r["name"],
            }
            for key, xy in (("original", r["gauge"]), ("agency", loc)):
                p = Point(TRANSFORM(*xy))
                nearest = min(net, key=lambda k: p.distance(net[k][1]))
                z = float(next(dem.sample([p.coords[0]]))[0])
                assert abs(z) < 100
                f = line.project(p, normalized=True)
                row[key] = {
                    "coords": xy,
                    "bed": z,
                    "nearest": nearest,
                    "axis_m": p.distance(line),
                    "x": f * data["end_m"],
                    "left": line.is_closed
                    or bool(line.offset_curve(1).distance(p) < p.distance(line)),
                }
            assert row["original"]["bed"] == r["bed"]
    save("pins.json", out)


def stage(net, c, vol):
    """Mean stage proxy from equivalent reach storage at uniform level."""
    k = net.channel_ids.index(c)
    _, _, length, _, end = net.channels[k]
    mid = net.midpoints[k]
    levels = np.arange(-5, 6, 0.001)
    a = np.array([area_at(s, levels) for s in end])
    m = np.array([area_at(s, levels) for s in mid])
    v = length * (0.25 * (a[:-1] + a[1:]) + 0.5 * m).mean(0)
    assert v[0] < vol.min() and v[-1] > vol.max() and np.all(np.diff(v) >= 0)
    return np.interp(vol, v, levels)


class Meter(Bank):
    grouped = True

    def sample(self, j, x, **kw):
        if not self.active or j not in self.rows:
            return self.read(j, x, **kw)
        idx, area, *_ = self.rows[j]
        val = np.array([self.read(k, x, **kw) for k in idx])
        self.logs.append(val)
        return float(area @ val)


def run(pkg, c, mode):
    with patch.object(rt, "initialize", research_start.initialize):
        st, proof, obs, _ = rt.start(c)
    w, src, g, i, last, tr, clock, *_ = st
    pins = json.loads((HERE / "pins.json").read_bytes())
    names = [s[0] for s in obs]
    js = [names.index(r["name"]) for r in pins.values()]
    additional = []
    for r, j in zip(pins.values(), js, strict=True):
        name, k, x = obs[j]
        assert g.channel_ids[k] == r["channel"]
        x1 = r["agency"]["x"]
        assert 0 <= x1 <= g.net.length[k] + 0.01
        r["delta_m"] = float(x1 - x)
        additional.append((name, k, min(x1, g.net.length[k])))
    with np.load(rt.HERE / (c + "-margin.npz")) as z:
        ref = z["y"]
    if mode != "positions":
        with patch.dict(lanes.SITES, {"emmaton": ("EMM",)}):
            bank = Meter(tr, g, "emmaton", mode)
        bank.logs = []
    low = float("inf")

    def audit(j, q, *_):
        nonlocal low
        for v in (q.c, q.cp, q.cn):
            assert np.isfinite(v).all()
            low = min(low, float(v.min()))

    rr, y, _, b = rt.qd.run(
        w, src, g, i, last, obs + additional, every=3, start=tr, tally=audit
    )
    d = rt.validate(c, st, proof, rr, y, b, low)
    bulk = y[:, : len(names)].copy()
    delta = float(abs(bulk - ref).max())
    d["change"] = delta
    t = clock[rr]
    if mode == "positions":
        np.testing.assert_array_equal(bulk, ref)
        net, _ = network.read(
            pkg
            / ("20261119T1200Z-asof" if c == "nov19" else "run")
            / "output/hist_fc_mss.h5",
            100,
            4,
        )
        out = {}
        for p, (s, r) in enumerate(pins.items()):
            j = js[p]
            k = obs[j][1]
            z = stage(net, r["channel"], w.volume[: last + 1, k])
            a = r["agency"]
            support = (a["nearest"] == r["channel"]) & (z[rr] > a["bed"])
            r.update(
                wet=int(support.sum()),
                dry_original=int((z[rr] <= r["original"]["bed"]).sum()),
                n=len(t),
                max_difference=float(abs(y[:, len(names) + p] - ref[:, j]).max()),
            )
            out[s] = z[rr]
            if s == "EMM":
                # Mean of the 24.84 h minima available up to issue.
                n = round(24.84 * 3600 / g.dt)
                past = z[: i + 1]
                out["lows"] = past[-(len(past) // n) * n :].reshape(-1, n).min(axis=1)
                out["flow"] = w.flow[rr, k, :].astype(float).mean(1)
            bulk[support, j] = y[support, len(names) + p]
        d["pins"] = pins
        np.savez_compressed(
            HERE / (c + "-positions.npz"), y=bulk, t=t, raw=y[:, len(names) :], **out
        )
    elif mode == "partition":
        assert delta < 1.0e-5
    else:
        assert len(bank.logs) == 2 * len(t)
        j = obs[names.index(rt.EMM)][1]
        weights = bank.rows[j][1]
        np.testing.assert_allclose(weights[0:3], weights[3:6], rtol=0, atol=1e-15)
        logs = np.array(bank.logs).reshape(len(t), 2, 6)
        np.testing.assert_allclose(
            logs[:, 0, :] @ weights, bulk[:, names.index(rt.EMM)], rtol=1e-12
        )
        d["lateral_residual"] = bank.worst
        np.savez_compressed(
            HERE / (c + "-memory.npz"), t=t, y=bulk, logs=logs, weights=weights
        )
    save(c + "-" + mode + ".json", d)
    print(c, mode, low, delta)


if __name__ == "__main__":
    for mode in sys.argv[3:]:
        run(Path(sys.argv[1]), sys.argv[2], mode)
