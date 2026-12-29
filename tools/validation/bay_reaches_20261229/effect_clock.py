"""Apply the frozen presentation-only relationship on changed hydraulic clocks."""

from pointwave import (
    HERE,
    HIST,
    SCR,
    dates,
    json,
    labels,
    np,
    pd,
    prior_inputs,
    qual,
    reg,
    save,
    sensor,
    sys,
)
from meter_ec import digest
from unittest.mock import patch
from region_review import BANDS

results = SCR / "crossed"
results.mkdir(exist_ok=True)
basekeys = ("medflow", "medhalfclock", "medtwothirds", "medface", "medexact")
methods = ("unchanged", "half", "distance", "impulse")
tests = ("ideal", "high", "low", "early", "late", "daygap")


def freeze_clock():
    status = {}
    for c in dates:
        t, y, names, target, _ = prior_inputs(c, "prior")
        if c == "sep18":
            idx = json.loads((HERE / "september-cloudzero-forecast.json").read_bytes())[
                "index"
            ]
            stamp = json.loads((HERE / "sep18-point-motion.json").read_bytes())
        else:
            meta = json.loads((HIST / c / (c + "-warm.json")).read_bytes())
            idx = [
                meta["names"].index(
                    {
                        "OH4": "Old R at Highway 4",
                        "VCU": "Victoria Canal near Byron",
                    }.get(n, n)
                )
                for n in names
            ]
            stamp = json.loads((HERE / "point-motion.json").read_bytes())[c]
        with np.load(SCR / (c + "-prelocation.npz")) as f:
            tm, prev = f["t"], f["points"]
        with np.load(SCR / (c + "-motion.npz")) as f:
            assert {k: digest(a) for k, a in f.items()} == stamp["hash"]
            motion = list(zip(f["travel"].T, f["net"].T, f["flip"].T, f["amp"]))
        for field in basekeys:
            p = prior_inputs(c, field)[-1]
            for chk in tests:
                active = {k: [] for k in methods}
                sel = {k: p.copy() for k in methods}
                for j, n in enumerate(names):
                    warm = (tm, prev[:, idx[j]]) if idx[j] < 35 else None
                    obj, _ = sensor(t, y[:, j], target, p[:, j], warm, chk, motion[j])
                    for k in obj:
                        if k not in sel:
                            continue
                        sel[k][:, j] = obj[k]
                        active[k].append(n)
                for k, a in sel.items():
                    if field == "medflow" and chk == "ideal":
                        baseline = json.loads((HERE / "renewal-lock.json").read_bytes())
                        assert baseline[c + "-ideal" + k]["hash"] == digest(a)
                    tag = c + "-" + chk + field + k
                    assert np.isfinite(a).all() and a.min() >= 0
                    np.savez(results / (tag + ".npz"), t=target, y=a)
                    status[tag] = dict(coverage=len(active[k]), hash=digest(a))
    save("effect-lock.json", status)


def evaluate():
    index = json.loads((HERE / "effect-lock.json").read_bytes())
    records = []
    for c in dates:
        h, y, labels0, base, hold = labels(c)
        for chk in tests:
            table = {}
            for field in basekeys:
                for m in methods:
                    tag = c + "-" + chk + field + m
                    with np.load(results / (tag + ".npz")) as f:
                        p = f["y"]
                    assert index[tag]["hash"] == digest(p)
                    table[field + m] = p
            for band, (lo, hi) in {**BANDS, "five": (0.0, 120.0)}.items():
                j = (h > lo) & (h <= hi)
                ok = np.isfinite(y[j])
                n = ok.sum(0)

                def rms(x):
                    return np.sqrt(
                        np.where(ok, (y[j] - x) ** 2, 0.0).sum(0) / np.maximum(n, 1)
                    )

                a = {k: rms(v[j]) for k, v in table.items()}
                r = rms(base[j])
                u = rms(hold)
                for z in np.flatnonzero(n >= 24):
                    records.append(
                        dict(
                            case=c,
                            check=chk,
                            band=band,
                            site=labels0[z],
                            n=n[z],
                            prior=r[z],
                            hold=u[z],
                            omitted=2 <= z < 10,
                            **{k: v[z] for k, v in a.items()},
                        )
                    )
    df = pd.DataFrame(records)
    totals = []
    for chk, b in df.groupby("check"):
        b.to_csv(HERE / f"effect-{chk}.csv", index=False)
        for band, f in b.groupby("band"):
            d = f[f.case != "sep18"]
            for scope, g in [
                ("all", d),
                ("omitted", d[d.omitted]),
                ("new", f[f.case == "sep18"]),
            ]:
                for k in table:
                    r = g[k]
                    z = r - g.prior
                    totals.append(
                        dict(
                            check=chk,
                            scope=scope,
                            key=k,
                            band=band,
                            n=len(g),
                            rmse=r.mean(),
                            mean=z.mean(),
                            wins=(z < 0).sum(),
                            hold=(r < g.hold).sum(),
                            hold_n=g.hold.notna().sum(),
                            veto=(z > 0.05 * g.prior).sum(),
                            stress=(z / g.prior * 100).max(),
                            vsread=(r - g.medflowimpulse).mean(),
                            worst=g.site.loc[z.idxmax()],
                        )
                    )
    pd.DataFrame(totals).to_csv(HERE / "effect-summary.csv", index=False)
    with patch.object(reg, "SCR", results):
        q, summary = qual(["ideal" + k for k in table])
    save("effect-skill.json", summary)
    save("effect-qual.json", q)


if __name__ == "__main__":
    if sys.argv[1] == "lock":
        freeze_clock()
    elif sys.argv[1] == "assess":
        evaluate()
