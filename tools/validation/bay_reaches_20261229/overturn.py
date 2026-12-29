"""Validation driver for the vertical slice. One task per lab and setting."""

import sys, time
from plane import Plane, H, G, HERE, ROME
import pandas as pd
import numpy as np
from scipy.stats import spearmanr


def along(tank, gate, times):
    records = []
    for t in times:
        tank.advance(t)
        records.append(tank.record(gate))
    return pd.DataFrame(records)


CONFIG = {
    "free": {},
    "walls": {"solid": True},
    "loss": {"nu": 1e-5, "K": 1e-6},
    "limit": {"theta": 1.0},
    "twice": {"ratio": 2.0},
    "sealed": {"solid": True, "theta": 1.0},
}


def cases(lab, n, setting, keys=None):
    options = CONFIG[setting]
    if lab == "rome":
        for j, (rho, nt, dist, ref, F) in enumerate(ROME, 1):
            b = G * (rho / 1000.0 - 1.0)
            u = (H * b) ** 0.5
            end = nt * 0.15 / u
            B = Plane(3.0, H, n, b, **options)
            B.fill(0.15)
            yield (
                str(j),
                B,
                0.15,
                np.arange(int(end / 0.04) + 1) * 0.04,
                ref,
                None,
                [(0.0, end), (2 * 0.15 / u, end)],
            )
    if lab == "tai":
        from taiwan import recover

        src, obs = recover()
        for e, p in sorted(src.items()):
            if keys and e not in keys:
                continue
            B = Plane(2.4, H, n, G * p["mean"], **options)
            B.fill(0.964, p["h"], p["lo"] / p["mean"], p["up"] / p["mean"])
            yield (
                e,
                B,
                0.964,
                np.arange(145) / 24.0,
                obs[e]["v"],
                obs[e],
                [(2.5, 6.0), (3.0, 5.0)],
            )
    if lab == "delft":
        B = Plane(2.4, 0.40, n, G * 0.02, **options)
        B.fill(1.2)
        yield "noair", B, 1.2, np.arange(481) * 0.25, None, None, []


def run(lab, n, setting, keys=None):
    out = []
    records = []
    label = f"turn-{lab}-{n}-{setting}"
    if keys:
        label += "-part"
    start = time.monotonic()
    for key, B, gate, times, v, r, periods in cases(lab, n, setting, keys):
        z = along(B, gate, times)
        z["case"] = key
        records.append(z)
        print(
            key,
            round(time.monotonic() - start, 1),
            int(z.step.max()),
            "energy",
            round(z.energy.max(), 5),
            flush=True,
        )
        base = dict(
            case=key,
            grid=n,
            option=setting,
            tip_end=z.tip.iloc[-1],
            exchanged=z.gate.iloc[-1],
            mixed=z.mix.iloc[-1],
            energy=z.energy.iloc[-1],
            excess=z.energy.max() - 1,
            scalar=z.salt.max(),
            div=z["div"].max(),
            low=z.low.min(),
            high=z.peak.max(),
            courant=z.cfl.max(),
        )
        if lab == "delft":
            out.append(base)
        for lo, hi in periods:
            zz = z[(z.t >= lo - 1e-9) & (z.t <= hi + 1e-9)]
            for k in ["tip", "tenth", "column", "base"]:
                speed, zero = np.polyfit(zz.t, zz[k], 1)
                out.append(
                    dict(
                        **base,
                        detector=k,
                        early=lo == periods[0][0],
                        speed=speed,
                        err=speed - v,
                        err_pct=100 * (speed / v - 1),
                        within=(r["vmin"] <= speed <= r["vmax"]) if r else None,
                    )
                )

    a = pd.DataFrame(out)
    a.to_csv(HERE / (label + ".csv"), index=False)
    p = pd.concat(records)
    # The full diagnostic track is only needed for phase and reflection.
    if lab != "tai":
        p.to_csv(HERE / (label + "-tracks.csv"), index=False)
    if lab == "delft":
        print(p.loc[p.gate.idxmax(), ["t", "gate"]])
    else:
        sel = a.query("detector=='tip' and early==True")
        print(
            "N / MAE / signed / mean pct / max energy excess / max salt",
            len(sel),
            sel.err.abs().mean(),
            sel.err.mean(),
            sel.err_pct.mean(),
            sel.excess.max(),
            sel.scalar.max(),
        )
        print(
            "rho / in range",
            spearmanr(sel.speed, sel.speed - sel.err).statistic,
            sel.within.sum(),
        )


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4:] or None)
