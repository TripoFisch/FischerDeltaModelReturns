"""Can a short measured history predict the next 14 days at its own gauge?

The hydraulic replays have historical boundary information, the local fits
only see observations through the issue clock. Shared support in every row.
"""

from region_review import CASES, assembly
from coupled import HIST
from sherman import HERE, SCR
from replay_tide import PRIOR, HERE as TR
from meter_ec import digest
from warm import sha
import numpy as np
import pandas as pd
import json


def data(c):
    d = HIST / c
    meta = json.loads((d / (c + "-warm.json")).read_bytes())
    path = d / (c + "-truth.npz")
    assert meta["truth"] == sha(path)
    with np.load(path) as raw:
        i = meta["issue"]
        t, y = raw["time"][: i + 1], raw["values"][: i + 1]
    with np.load(PRIOR / (c + "-observed.npz")) as f:
        names = f["names"].tolist()
        times = f["t"]
    j = [
        meta["names"].index(
            {"VCU": "Victoria Canal near Byron", "OH4": "Old R at Highway 4"}.get(s, s)
        )
        for s in names
    ]
    assert sorted(j) == list(range(43)) and j[2:10] == list(range(35, 43))
    assert times[0] - 900 == t[-1] and np.all(times % 900 == 0)
    return t, y[:, j], names, times


def basis(h, period):
    phase = h * (2 * np.pi / period)
    return np.stack(
        [
            np.ones(len(h)),
            np.cos(phase),
            np.sin(phase),
            np.cos(2 * phase),
            np.sin(2 * phase),
        ],
        axis=-1,
    )


def predict(t, y, origin, target):
    ok = np.isfinite(y) & (t > origin - 7 * 86400) & (t <= origin)
    hours = (origin - t[ok]) // 3600
    if len(np.unique(hours)) < 126 or t[ok][-1] < origin - 10800:
        return None
    pre = t[ok]
    assert np.max(pre) <= origin and np.min(target) > origin
    z = y[ok]
    ahead = (target - origin) / 3600
    last = pre > origin - 25 * 3600
    if not last.any():
        return None
    db = {a: b for a, b in zip(pre, z)}
    earlier = origin - 86400 + (target - origin - 1) % 86400 + 1
    assert earlier.max() <= origin
    out = dict(
        held=np.full_like(ahead, z[-1]),
        week=np.full_like(ahead, z.mean()),
        day=np.full_like(ahead, z[last].mean()),
        repeat=np.array([db.get(k, np.nan) for k in earlier]),
    )
    for name, length in [("sun", 24.0), ("moon", 24.8412)]:
        x = basis((pre - origin) / 3600, length)
        beta, _, rank, _ = np.linalg.lstsq(x, z, rcond=None)
        if rank < 5:
            return None
        tidal = basis(ahead, length) @ beta - beta[0]
        out[name] = np.clip(beta[0] + tidal, z.min(), z.max())
        out[name + "fade"] = np.clip(
            z[last].mean() + tidal * np.exp(-ahead / 72.0), z.min(), z.max()
        )
    return out


def freeze():
    hashes = {}
    for c in CASES:
        t, y, names, target = data(c)
        r = {}
        for j, n in enumerate(names):
            p = predict(t, y[:, j], t[-1], target)
            if p is None:
                continue
            for k, x in p.items():
                r.setdefault(k, np.full((len(target), len(names)), np.nan))[:, j] = x
        np.savez_compressed(SCR / (c + "-only.npz"), **r)
        hashes[c] = dict(
            before=digest(y),
            clock=digest(t),
            kernels={k: digest(x) for k, x in r.items()},
            sites=[n for n, x in zip(names, r["held"][0]) if np.isfinite(x)],
        )
    (HERE / "past-only-freeze.json").write_text(json.dumps(hashes, indent=2) + "\n")


def score():
    hashes = json.loads((HERE / "past-only-freeze.json").read_bytes())
    rows = []
    denied = []
    for c in CASES:
        t, m, names, target = data(c)
        assert digest(m) == hashes[c]["before"]
        with np.load(SCR / (c + "-only.npz")) as f:
            p = {k: f[k] for k in f.files}
        assert all(digest(z) == hashes[c]["kernels"][k] for k, z in p.items())
        h, y, held, sites, models = assembly(c, ["leastref", "anchormed", "floathalf"])
        assert sites == names and np.array_equal(h, (target - t[-1]) / 3600.0)
        bad = np.isfinite(p["held"][0]) & ~np.isclose(p["held"][0], held, rtol=1.0e-10)
        for j in np.flatnonzero(bad):
            denied.append(
                dict(case=c, station=names[j], original=held[j], local=p["held"][0, j])
            )
        p.update(models)
        bands = {"whole": (0, 336), "first5": (0, 120), "week2": (168, 336)}
        bands.update({"day" + str(i): (24 * (i - 1), 24 * i) for i in range(1, 15)})
        for use_lag in [True, False]:
            items = {k: x for k, x in p.items() if use_lag or k != "repeat"}
            good = np.isfinite(y) & ~bad
            for x in items.values():
                good &= np.isfinite(x)
            for band, (l, r) in bands.items():
                ok = good & ((h > l) & (h <= r))[:, None]
                count = ok.sum(0)
                err = {
                    k: np.sqrt(
                        np.where(ok, (x - y) ** 2, 0).sum(0) / np.maximum(count, 1)
                    )
                    for k, x in items.items()
                }
                for j in np.flatnonzero(count >= 24):
                    rows.append(
                        dict(
                            case=c,
                            site=names[j],
                            excluded=2 <= j < 10,
                            n=count[j],
                            common=use_lag,
                            band=band,
                            **{k: x[j] for k, x in err.items()},
                        )
                    )
    pd.DataFrame(denied, columns=["case", "station", "original", "local"]).to_csv(
        HERE / "past-only-conflicts.csv", index=False
    )
    b = pd.DataFrame(rows)
    b.to_csv(HERE / "past-only-detail.csv", index=False)
    table = []
    for (sel, band), part in b.groupby(["common", "band"]):
        for cat, x in [
            ("all", part),
            ("held", part[part.excluded]),
            ("given", part[~part.excluded]),
        ]:
            for k in p:
                z = x[k]
                if not z.notna().any():
                    continue
                assert z.notna().all()
                table.append(
                    dict(
                        common=sel,
                        group=cat,
                        band=band,
                        method=k,
                        n=len(x),
                        count=x.n.sum(),
                        average=z.mean(),
                        median=z.median(),
                        beat_hold=int((z < x.held).sum()),
                        beat_model=int((z < x.prior).sum()),
                        worst_margin=(z - x.held).max(),
                        equal=(z == x.held).sum(),
                    )
                )
    a = pd.DataFrame(table)
    a.to_csv(HERE / "past-only-aggregate.csv", index=False)
    print("Exclusions", len(denied))
    print(
        a[(a.group == "all") & a.common & (a.band == "whole")]
        .round(2)
        .to_string(index=False)
    )


if __name__ == "__main__":
    import sys

    if "fit" in sys.argv:
        freeze()
    else:
        score()
