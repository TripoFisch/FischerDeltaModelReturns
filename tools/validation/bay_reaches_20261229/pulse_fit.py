"""Fast residuals on pre-start windows only. Retain the precise signed-flow references."""

from unittest.mock import patch

import numpy as np

import other_gauges as g
import rotation as clock
from response_fit import EXTRA, mask, proposals
from rotation import CASES, SCR, digest, history, json, mean, mt, pivot, save

ROOT = SCR / "turns"
ROOT.mkdir(exist_ok=True)


def displacement(x, y, water, demand):
    z, info = proposals(x, y, water, demand)
    base = z["blend"]
    v = np.isfinite(y)
    rate = np.sqrt(np.mean(y[v] ** 2)) if v.any() else None
    info["rms"] = float(rate) if rate is not None else None
    model = mean(x, 100)
    u = np.arange(len(x))
    wave = x - model
    approx = model + info["gain"] * np.interp(u + info["phase_minutes"] / 15.0, u, wave)
    residual = (y - approx)[v]
    periods = [12.4206012, 23.93447, 6.2103006]
    past = np.arange(1 - len(x), 1)[v] / 4.0
    t = np.arange(0.5, len(water) + 0.5) / 12.0
    q = np.c_[np.ones(len(past)), past / 24.0]
    for name, modes in [
        ("solar", [24.0, 12.0, 8.0, 6.0, 4.0]),
        ("fast", [12.4206012 / i for i in range(4, 9)]),
    ]:
        osc = np.zeros_like(base)
        if info["sparse"] and len(residual) >= 144:
            # Detrend before removing the primary tide. Do not continue a
            # linear trend into week two.
            a = residual - q @ np.linalg.lstsq(q, residual, rcond=None)[0]
            C = mt.basis(past, periods)
            A = mt.basis(past, modes)
            W = np.linalg.lstsq(C, A, rcond=None)[0]
            X = A - C @ W
            weights = np.linalg.solve(
                X.T @ X + 0.01 * len(a) * np.eye(X.shape[1]), X.T @ a
            )
            osc = pivot((mt.basis(t, modes) - mt.basis(t, periods) @ W) @ weights)
        z[name] = base + 0.25 * osc
        z[name + "small"] = base + osc / 16
        z[name + "reverse"] = base - 0.25 * osc
    volume = max(
        abs((a - water).sum()) / max(1.0, abs(water).sum()) for a in z.values()
    )
    assert volume < 1e-10 and all(np.isfinite(a).all() for a in z.values())
    info["volume"] = float(volume)
    return z, info


def freeze():
    old = json.loads((mt.HERE / "others-seal.json").read_text())["records"]
    loc = json.loads((mt.HERE / "others-locations.json").read_text())
    source = dict(g.series(2026))
    records = {}
    for case in CASES:
        st, _ = history(case)
        w, _, net, i, _, _, times = st[:7]
        for ch, site in g.REGISTER.items():
            frac = loc[str(ch)]["fraction"]
            flow = w.flow[1:, net.channel_ids.index(ch)].astype(float) @ np.array(
                [1 - frac, frac]
            )
            arch = source[site][0]
            for row in clock.scenarios() + [(k, 0, 0, 0, 1.0, False) for k in EXTRA]:
                test = row[0]
                tag = f"{case}-{ch}-{test}-axis"
                use = mask(arch, times[i], test) if test in EXTRA else arch
                with patch.object(clock, "options", displacement):
                    item = clock.forecast(
                        row, times[1:] - 150, flow, times, use, times[i], times[-1]
                    )
                if item is None:
                    assert tag not in old
                    continue
                t, fields, info = item
                assert all(digest(fields[k]) == h for k, h in old[tag]["hash"].items())
                z = {k: a for k, a in fields.items() if k not in old[tag]["hash"]}
                np.savez_compressed(ROOT / (tag + ".npz"), **z)
                records[tag] = dict(**info, hash={k: digest(a) for k, a in z.items()})
        print(case, len(records), flush=True)
        del w, st
    assert set(records) == {k for k in old if k.endswith("-axis")}
    save("pulse-seal.json", records)


if __name__ == "__main__":
    freeze()
