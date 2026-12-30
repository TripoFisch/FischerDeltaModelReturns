"""Evaluate registered candidate networks on aligned open development measurements."""

import json
import pickle
import sys
from pathlib import Path

import numpy as np
from components import OMEGA, components, read, screen
from fdmr_plugins.dsm2.driver import DATUM
from fdmr_plugins.dsm2.operated_quality import clock_of
from transient import MODES, simulate
from water import CASES, SITES, digest

HERE = Path(__file__).resolve().parent


def observations(x, d, t):
    rows, receipts = read(x / "turner", d)
    archive = json.loads(
        (HERE.parent / "delta_turner_maps_20261230/flow.json").read_bytes()
    )["receipts"]
    assert all(archive[k] == v for k, v in receipts.items())
    y, _ = screen(rows, t)
    earlier, _ = screen(rows, np.arange(t[0] - 86400, t[0], 900))
    hold = {}
    for s in SITES:
        ok = np.flatnonzero(np.isfinite(earlier[s, 20]))
        if len(ok):
            hold[s] = (float(earlier[s, 20][ok[-1]]), int(95 - ok[-1]))
    return y, hold


def inputs(w, x, d):
    date = CASES[d]
    src = (
        x / "season/09-18" if d == "09-18" else w if d == "11-19" else w / d
    ) / "network.pickle"
    assert digest(src) == date["water_sha256"] and DATUM == "NAVD88"
    with src.open("rb") as f:
        g, h, _, z = pickle.load(f)
    t = clock_of(g, h)
    ix = np.flatnonzero((t >= date["issue"]) & (t <= date["last"]))
    assert t[ix[0]] == date["issue"] and np.all(np.diff(t[ix]) == 300)
    net = dict(np.load(x / "turnerfork" / (d + ".npz")))
    np.testing.assert_array_equal(t[ix[3::3]], net["clock"])
    k = g.channel_ids.index(172)
    assert g.node_ids[g.net.up[k]] == 140 and g.node_ids[g.net.down[k]] == 26
    q = h.flow[ix, k].astype(float).mean(axis=1)
    frac = 1571 * 0.3048 / g.net.length[k]
    baseline = h.flow[ix[3::3], k].astype(float) @ np.array([1.0 - frac, frac])
    np.testing.assert_allclose(net["TRNq"], baseline, atol=1e-10)
    plan = json.loads(
        (HERE.parent / "delta_turner_fork_20261230/paths.json").read_bytes()
    )["dem_zero"]
    a = z[k][ix].astype(float)
    b = z[g.channel_ids.index(30)][ix].astype(float)
    f = plan["west_fraction_30"] * (b.shape[1] - 1)
    j = int(f)
    dz = b[:, j] + (f - j) * (b[:, j + 1] - b[:, j]) - a[:, -1]
    level = a.mean(axis=1)
    dz[1:] = 0.5 * (dz[:-1] + dz[1:])
    level[1:] = 0.5 * (level[:-1] + level[1:])
    return net, q, level, h.volume[ix, k].astype(float), dz, plan


def measurement(q, y, level=False):
    mask = np.isfinite(y)
    out = {"n": int(mask.sum())}
    if not mask.any():
        return out
    e = q[mask] - y[mask]
    out["bias"] = float(e.mean())
    if level:
        e -= e.mean()
    out.update(mae=float(abs(e).mean()), rmse=float(np.mean(e * e) ** 0.5))
    c = components([q, y])
    if c is not None:
        out.update(
            delay=float(-np.angle(c[0] * c[1].conjugate()) / (60 * OMEGA)),
            amplitude=float(abs(c[0])),
            truth_amp=float(abs(c[1])),
        )
    if not level:
        a = q[mask]
        b = y[mask]
        fast = (abs(a) > 5) & (abs(b) > 5)
        off = np.sign(a) != np.sign(b)
        out.update(
            wrong=int(off.sum()),
            fast=int(fast.sum()),
            opposed=int((off & fast).sum()),
            gross=float(abs(a).sum() / abs(b).sum()),
        )
    return out


def run(w, x, d):
    net, q, stage, v, dz, plan = inputs(w, x, d)
    change, heads, deriv, b, volume_ratio, err, bal = simulate(
        net, q, stage, v, dz, plan
    )
    t = net["clock"]
    observed, hold = observations(x, d, t)
    mark = np.load(x / "heatreturns/pulse" / (d + ".npz"))
    keep = np.searchsorted(t, mark["t"])
    np.testing.assert_array_equal(t[keep], mark["t"])
    concentration = np.zeros(len(t))
    concentration[keep] = mark["base"][:, 1]
    present = concentration > 0.01
    rising = np.diff(concentration, prepend=0) > 0
    groups = {
        "rising": present & rising,
        "falling_or_steady": present & ~rising,
        "other": ~present,
    }
    data = {
        "day": d,
        "issue": int(t[0] - 900),
        "stages": [float(stage.min()), float(stage.max())],
        "max_port_difference": float(abs(dz).max()),
        "head_residual": err,
        "continuity": bal,
        "identity": float(abs(change[:, :, 0]).max()),
        "tests": {},
        "hold": {},
    }
    for s, (value, age) in hold.items():
        data["hold"][s] = {
            "age_quarters": age,
            "score": measurement(np.full(len(t), value), observed[s, 20]),
        }
    for j, mode in enumerate(MODES):
        arms = b[1:, j, :]
        trial = {
            "stations": {},
            "opposite": int((arms[:, 0] * arms[:, 1] < 0).sum()),
            "intervals": len(arms),
            "area_inventory": [
                float(f(volume_ratio[:, j])) for f in (np.min, np.mean, np.max)
            ],
            "peak_extra_head": float(abs(heads[:, :, j]).max()),
        }
        for s, (code, feet) in SITES.items():
            k = list(net["codes"]).index(code)
            frac = feet * 0.3048 / net["length"][k]
            a = net["start"][k]
            z = net["end"][k]
            cap = 0.5 * net["length"][k] * net["width"][k]
            current = (
                net[s + "q"]
                + change[:, k, j]
                + cap * ((1 - frac) * deriv[:, a, j] - frac * deriv[:, z, j])
            )
            level = net[s + "z"] + heads[:, a, j] * (1 - frac) + heads[:, z, j] * frac
            trial["stations"][s] = {
                "flow": measurement(current, observed[s, 20]),
                "stage": measurement(level, observed[s, 1], True),
            }
            if s == "TRN":
                trial["passage"] = {
                    name: measurement(current[mask], observed[s, 20][mask])
                    for name, mask in groups.items()
                }
                for m in trial["passage"].values():
                    for key in ("delay", "amplitude", "truth_amp"):
                        m.pop(key, None)
        data["tests"][mode] = trial
    previous = json.loads(
        (HERE.parent / "delta_heat_returns_20261230/direction.json").read_bytes()
    )[d]["TRN"]
    for key in ("rising", "falling_or_steady"):
        a = data["tests"]["identity"]["passage"][key]
        z = previous[key]
        assert a["n"] == z["matches"]
        if a["n"]:
            assert a["wrong"] == z["wrong"]
    return data


if __name__ == "__main__":
    d = sys.argv[4]
    result = run(Path(sys.argv[1]), Path(sys.argv[2]), d)
    (Path(sys.argv[3]) / (d + ".json")).write_text(
        json.dumps(result, allow_nan=False, indent=1) + "\n"
    )
    print(d, result["continuity"], result["identity"], result["stages"], flush=True)
