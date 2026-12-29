"""Reconstruct a two-colour reading proxy. Leave water and salt untouched.

Left and right are defined looking toward 428. Branches 463 and 522
approach from the left. Concentration anomalies are equal and opposite.
This is a diagnostic of an unresolved moment, not an additional salt flux.
"""

from sherman import save, SCR, HERE
from meter_ec import digest
from region_review import CASES, BANDS, assembly
import pandas as pd, numpy as np, json, sys


def go(c):
    receipt = json.loads((HERE / f"{c}-hunter.json").read_bytes())
    with np.load(SCR / f"{c}-hunter.npz") as f:
        data = {k: f[k] for k in f.files}
    assert {k: digest(x) for k, x in data.items()} == receipt["digest"]
    guard = pd.read_csv(HERE / "hunter-turns.csv").groupby("branch").side
    assert (
        guard.min()[463] > 0
        and guard.max()[543] < 0
        and guard.min()[523] > 0
        and guard.max()[522] < 0
    )
    sh = pd.read_csv(HERE / "analogue-shape.csv")
    row = sh[(sh.channel == 528) & (sh.case == c)].iloc[0]
    q = data["q"]
    a = data["arrivals"]
    b = data["ends"]
    vol = data["volume"]
    reach = data["reach"]
    n = data["junction"][:, 1]
    N = len(a)
    streams = np.maximum(a.reshape(-1, 2, 2), 0.0)
    f = streams[:, :, 0] / np.maximum(streams.sum(2), 1.0e-12)
    feed = np.column_stack([q[:, 0], -q[:, 1]]) > 0.0
    active = (np.minimum(f, 1 - f) > 0.05) & feed
    delta = b[:, ::2] - b[:, 1::2]
    dual = delta * np.minimum(f, 1 - f) * active
    logs = []
    for j in [0, 1]:
        valid = active[:, j]

        def med(v):
            return float(np.median(abs(v[valid]))) if valid.sum() else None

        logs.append(
            dict(
                case=c,
                node=[376, 428][j],
                inflow=feed[:, j].sum(),
                both=valid.sum(),
                total=len(q),
                gap=med(delta[:, j]),
                positive=(delta[valid, j] > 0).sum(),
                bound=med(dual[:, j]),
                reach_max=float(abs(dual[:, j]).max()),
            )
        )
    # Convex translations at <=1/2 cell per step or along characteristics.
    # Compare the same means and direction history at both resolutions.
    out = {}
    for count in [2, 16]:
        x = (np.arange(count) + 0.5) / count
        s = np.zeros((count, 7))
        K = np.array([0.0, 0.15, 1.0, 0.15, 0.0, 0.15, 0.15])
        seq = []
        for j in range(N):
            m = q[j].mean()
            d = 300 * m / vol[j].sum()
            rate = 300 * np.pi**2 * K * 0.05 * abs(m) / (row.width**3)
            inject = dual[j, int(m < 0)]
            entry = np.array([inject] * 3 + [abs(inject), abs(inject), -inject, 0.0])
            if count == 2:
                nt = 1 + int(2 * abs(d) * count)
                co = abs(d) * count / nt
                for _ in range(nt):
                    shifted = np.roll(s, int(np.sign(d)), axis=0)
                    shifted[0 if m >= 0 else -1] = entry
                    s = ((1 - co) * s + co * shifted) * np.exp(-rate / nt)
            else:
                # The inlet is a face, half a cell from the first centre.
                src = x - d
                grid = np.r_[0.0, x, 1.0]
                p = np.vstack(
                    [entry if m >= 0 else s[0], s, entry if m <= 0 else s[-1]]
                )
                s = np.column_stack([np.interp(src, grid, r) for r in p.T])
                # Newly entered water only sees its advective travel time.
                age = np.minimum(1.0, (x if m > 0 else 1.0 - x) / max(abs(d), 1.0e-14))
                s *= np.exp(-rate * age[:, None])
            value = s[-count // 2 :].mean(0)
            seq.append(np.clip(value, -reach[j, 1], reach[j, 1]))
        v = np.asarray(seq)
        np.testing.assert_allclose(v[:, 5], -v[:, 1], atol=1.0e-12, rtol=0.0)
        assert np.all(v[:, 6] == 0.0)
        for l, key in enumerate(("open", "mix", "strong", "sort", "instant")):
            for sign, label in [(1, "plus"), (-1, "minus")]:
                out[f"{key}{count}{label}"] = reach[:, 1] + sign * v[:, l]
            np.testing.assert_allclose(
                (out[f"{key}{count}plus"] + out[f"{key}{count}minus"]) * 0.5,
                reach[:, 1],
                atol=1.0e-10,
                rtol=0.0,
            )
    # Geometry and junction alternatives stay within adjacent concentrations.
    inward = np.maximum(np.column_stack([a[:, 2:], q[:, 1]]), 0.0)
    src = np.column_stack([b[:, 2:], reach[:, 1]])
    average = np.divide(
        (inward * src).sum(1), inward.sum(1), out=n.copy(), where=inward.sum(1) > 1.0e-6
    )
    geo = pd.read_csv(HERE / "hunter-survey.csv").set_index("id")
    dist = geo.loc[[522, 523, 528]].to_line.to_numpy()
    out.update(
        prior=n,
        branch522=b[:, 2],
        branch523=b[:, 3],
        inner=reach[:, 0],
        mouth=reach[:, 1],
        mixed=average,
        volume=(reach * vol).sum(1) / vol.sum(1),
        nearby=np.average(src, axis=1, weights=1.0 / dist),
    )
    assert min(r.min() for r in out.values()) >= 0
    compressed = {k: y[2::3] for k, y in out.items()}
    compressed["flow"] = q[2::3, 1]
    compressed["dual"] = active[2::3].any(axis=1)
    np.savez_compressed(SCR / f"{c}-hunter-locked.npz", **compressed)
    return logs, {name: digest(z) for name, z in compressed.items()}


def score():
    status = json.loads((HERE / "hunter-freeze.json").read_bytes())
    rows = []
    for c in CASES:
        with np.load(SCR / f"{c}-hunter-locked.npz") as z:
            x = {k: z[k] for k in z.files}
        assert status[c] == {name: digest(z) for name, z in x.items()}
        h, y, hold, names, p = assembly(c, [])
        j = names.index("Hunter Cut at Montezuma Slough")
        np.testing.assert_array_equal(p["prior"][:, j], x["prior"])
        val = y[:, j]
        ref = np.full_like(val,hold[j])
        flow = x.pop("flow")
        dual = x.pop("dual")
        prior = x["prior"]
        for band, (l, r) in BANDS.items():
            for key, ok in {
                "both": np.ones(len(h), bool),
                "toward428": flow > 0,
                "toward376": flow < 0,
                "simultaneous": dual,
                "single": ~dual,
            }.items():
                m = (h > l) & (h <= r) & np.isfinite(val) & ok
                if m.sum() < 24:
                    continue
                for name, a in {**x, "hold": ref}.items():
                    e = a[m] - val[m]
                    base = prior[m] - val[m]
                    low = x["instant16minus"]
                    high = x["instant16plus"]
                    rows.append(
                        dict(
                            case=c,
                            band=band,
                            mode=key,
                            arm=name,
                            count=len(e),
                            before=np.sqrt(np.mean(base**2)),
                            after=np.sqrt(np.mean(e**2)),
                            bias=e.mean(),
                            centered=np.std(e),
                            prior_std=np.std(base),
                            change=abs((a - prior)[m]).mean(),
                            bracket=((val[m] >= low[m]) & (val[m] <= high[m])).mean(),
                            greater=(val[m] > high[m]).mean(),
                            less=(val[m] < low[m]).mean(),
                        )
                    )
    t = pd.DataFrame(rows)
    t.to_csv(HERE / "hunter-rms.csv", index=False)
    t["bad"] = t.after > 1.05 * t.before
    t["better"] = t.after < t.before
    t["difference"] = t.after - t.before
    agg = t.groupby(["arm", "band", "mode"]).agg(
        n=("case", "size"),
        before=("before", "mean"),
        after=("after", "mean"),
        wins=("better", "sum"),
        bad=("bad", "sum"),
        worst=("difference", "max"),
        bracket=("bracket", "mean"),
        high=("greater", "mean"),
        low=("less", "mean"),
    )
    agg["leaveout"] = t.groupby(["arm", "band", "mode"]).difference.apply(
        lambda x: (x.sum() - x.min()) / (len(x) - 1) if len(x) > 1 else np.nan
    )
    agg.to_csv(HERE / "hunter-rollup.csv")


if __name__ == "__main__":
    if sys.argv[1] == "lock":
        r = {}
        a = []
        for c in CASES:
            part, r[c] = go(c)
            a.extend(part)
        save("hunter-freeze.json", r)
        pd.DataFrame(a).to_csv(HERE / "hunter-feed.csv", index=False)
    else:
        score()
