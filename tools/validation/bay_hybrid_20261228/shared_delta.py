"""Separate shared errors, timing, background and unresolved station support."""

import numpy as np
from replay_tide import HERE as TR
from slough_exchange import split
from diagnosis import tidal
from sonde import REPORT
from breach import save
import qual
from paired_review import get


def decompose(x, d, o):
    ex = x - o
    ed = d - o
    total = 0.5 * (ex @ ex + ed @ ed)
    mean = 0.25 * ((ex + ed) @ (ex + ed))
    disagreement = 0.25 * ((ex - ed) @ (ex - ed))
    assert abs(total - mean - disagreement) < 1.0e-10 * total
    delta = float(ed @ ed - ex @ ex)
    a = (d - x).sum()
    radius = 2 * 0.03 * np.abs((d - x) * o).sum()
    return dict(
        n=len(o),
        joint=mean / total,
        difference=delta,
        variable_3pct_radius=radius,
        robust=bool(abs(delta) > radius),
        tie_offset=None if abs(a) < 1.0e-12 else float(delta / (2 * a)),
        observation_mean=float(o.mean()),
        observed_range=[o.min(), o.max()],
    )


def pairs():
    names, windows, _ = qual.verify()
    results = {}
    for c, (t, obs, dsm, hold, ix) in windows.items():
        with get(c, "prior") as z:
            values = z["y"][:, ix]
        result = results[c] = {}
        for j, n in enumerate(names):
            o = obs[:, j]
            d = dsm[:, j]
            x = values[:, j]
            mask = np.isfinite(o) & np.isfinite(d)
            assert np.isfinite(d).all()
            row = result[n] = decompose(x[mask], d[mask], o[mask])
            for v, label in ((x, "sturgeon"), (d, "qual")):
                r = split(o, v)
                row[label] = dict(
                    **r,
                    background_share=r["background"] / r["total"],
                    range=[v[mask].min(), v[mask].max()],
                    tide=tidal(t, o, v),
                )
    save("shared-error.json", results)
    for n in names:
        rows = [s[n] for s in results.values()]
        print(
            n,
            "shared%, slow%, fixed shift, stable count",
            round(100 * np.median([s["joint"] for s in rows]), 3),
            round(
                100 * np.median([s["sturgeon"]["background_share"] for s in rows]), 2
            ),
            [round(s["tie_offset"], 1) for s in rows],
            sum(s["robust"] for s in rows),
        )


def bank():
    results = {}
    for offset in (7, 8):
        rows = results[str(offset)] = {}
        for c, day, *columns in REPORT:
            time = (
                np.datetime64(f"2026-{day}T00:00:00", "s").astype(int) + 3600 * offset
            )
            with np.load(
                TR.parent / "bay_slough_physics_20261228" / (c + "-memory.npz")
            ) as m:
                ok = (m["t"] >= time) & (m["t"] < time + 86400)
                trace = m["logs"][ok, 0, :]
                assert len(trace) == 96
                up, down = trace[:, 2], trace[:, 5]
                a, b = columns[:3], columns[3:]
                rows[day] = dict(
                    observed=[a[1] - b[1], a[2] - a[0] - (b[2] - b[0])],
                    predicted=[up.mean() - down.mean(), np.ptp(up) - np.ptp(down)],
                    upper=[up.min(), up.mean(), up.max()],
                    lower=[down.min(), down.mean(), down.max()],
                )
        o = np.array([v["observed"] for v in rows.values()])
        v = np.array([v["predicted"] for v in rows.values()])
        print(
            offset,
            "sign,median magnitude ratio",
            (o * v > 0).sum(0),
            np.median(abs(v / o), axis=0),
        )
    save("bank-depth.json", results)


if __name__ == "__main__":
    pairs()
    bank()
