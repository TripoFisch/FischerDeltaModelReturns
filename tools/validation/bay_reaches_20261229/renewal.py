"""Local microscope applied to an independently changed interior state."""

from protect import (
    BANDS as BANDS,
    CASES,
    HERE,
    HIST,
    SCR,
    STRESS,
    assembly as assembly,
    basis as basis,
    data,
    defend,
    digest,
    json,
    np,
    pd,
    qual as qual,
    read,
    save,
    sys as sys,
)
from guardsep import state
import september
from unittest.mock import patch as patch

OUT = SCR / "renewal"
OUT.mkdir(exist_ok=True)
TESTS = "ideal high low early late daygap map swap anti".split()
arms = [
    "unchanged",
    "path",
    "current",
    "distance",
    "half",
    "impulse",
    "safe",
    "signed",
    "intercept",
    "shared",
    "short",
]


def sensor(t, y, target, prior, warm, stress, motion):
    p = defend(t, y, target, prior, warm, stress, motion)
    if "identity" not in p:
        return {}, None
    travel, net, flip, amp = motion
    f, dt, gap = STRESS[stress]
    shift = t + dt
    origin = target[0] - 900
    use = (shift <= origin - gap) & (shift > origin - 7 * 86400) & np.isfinite(y)
    earlier = shift[use]
    z = f * y[use]
    h = (target - origin) / 3600.0
    ts = (earlier[-6:-1] - earlier[-1]) / 3600.0
    slope, intercept = np.polyfit(ts, z[-6:-1], 1)
    e = z[-6:-1] - (ts * slope + intercept)
    band = max(
        3.0 * 1.4826 * np.median(abs(e - np.median(e))), 0.03 * abs(intercept), 1.0e-6
    )
    z[-1] = max(0.0, intercept + np.clip(z[-1] - intercept, -band, band))
    score = p["filtered"] - prior
    left = np.maximum(0.0, 1.0 - travel)
    taper = np.exp(-h / 6.2103)
    e = z[-1] - prior[0]
    a = dict(
        path=p["path"],
        current=prior + score * left,
        distance=prior + score * np.exp(-2 * travel),
        half=prior + score * (flip == 0) * np.exp(-h / 6.2103),
        impulse=prior + e * np.exp(-travel) * taper,
        safe=prior + e * np.maximum(0.0, 1 - 2 * travel) * taper,
        short=prior + score * taper,
    )
    rec = None
    if gap:
        a = {k: prior for k in a}
    if warm is not None and not gap:
        tm, prev = warm
        ok = earlier >= tm[0]
        pos = np.searchsorted(tm, earlier[ok])
        assert np.array_equal(tm[pos], earlier[ok])
        if np.unique(pos // 12).size >= 18:
            diff = z[ok] - prev[pos]
            bins = np.minimum(3, pos // 75)
            derivative = np.gradient(prev, 1.0 / 12.0)[pos]

            def fit(d, k):
                mat = np.column_stack([np.ones(k.sum()), d[k]])
                b = np.linalg.lstsq(mat, diff[k], rcond=None)[0]
                return b

            b = fit(derivative, ok[ok])
            b1 = fit(-derivative, ok[ok])
            np.testing.assert_allclose(b, b1 * [1, -1], atol=1.0e-8)
            check = pos <= 228
            if (1 - check).sum() >= 6 and check.sum() >= 24:
                part = fit(derivative, check)
                obs = diff[~check]
                rec = dict(
                    before=np.mean(abs(obs)),
                    later=np.mean(abs(obs - part[0])),
                    age=part[1],
                    fit=b[1],
                )
            sets = [
                diff[bins == k].mean() if np.any(bins == k) else 0.0 for k in range(4)
            ]
            sign = min(0.0, max(sets)) + max(0.0, min(sets))
            a["signed"] = prior + sign * np.exp(-travel) * taper
            a["intercept"] = prior + b[0] * np.exp(-travel) * taper
            a["shared"] = prior + (sign if sign * e > 0 else 0.0) * taper
    return {k: np.maximum(0.0, v) for k, v in a.items()}, rec


shifts = dict(
    zip(
        TESTS,
        "medflow robustup robustlow robustfast robustslow medflow robustmap robustswap robustanti".split(),
    )
)


def lock():
    cases = [*CASES, "sep18"]
    rows = []
    proof = {}
    for c in cases:
        if c == "sep18":
            t, y, names, target, baseline = state()
            idx = json.loads((HERE / "september-cloudzero-forecast.json").read_bytes())[
                "index"
            ]
            stamp = json.loads((HERE / "sep18-point-motion.json").read_bytes())
        else:
            t, y, names, target = data(c)
            m = json.loads((HIST / c / (c + "-warm.json")).read_bytes())
            idx = [
                m["names"].index(
                    {
                        "OH4": "Old R at Highway 4",
                        "VCU": "Victoria Canal near Byron",
                    }.get(n, n)
                )
                for n in names
            ]
            stamp = json.loads((HERE / "point-motion.json").read_bytes())[c]
        with np.load(SCR / (c + "-prelocation.npz")) as q:
            tm, prev = q["t"], q["points"]
        with np.load(SCR / (c + "-motion.npz")) as q:
            assert {k: digest(x) for k, x in q.items()} == stamp["hash"]
            motion = list(zip(q["travel"].T, q["net"].T, q["flip"].T, q["amp"]))
        for key in ["ideal", "weekly", "original"] if c == "sep18" else TESTS:
            if c == "sep18":
                nm = dict(ideal="medflow", weekly="leastref", original="cloudzero")[key]
                with np.load(september.D / (nm + "-prediction.npz")) as f:
                    y0 = f["forecast"]
                    assert (
                        digest(y0)
                        == json.loads(
                            (HERE / f"september-{nm}-forecast.json").read_bytes()
                        )["digest"]
                    )
                    prior = y0[:, :43].copy()
            else:
                with read(c, shifts[key]) as f:
                    np.testing.assert_array_equal(f["t"], target)
                    prior = f["y"]
            sel = {k: prior.copy() for k in arms}
            active = {k: [] for k in arms}
            for j, n in enumerate(names):
                warm = (tm, prev[:, idx[j]]) if idx[j] < 35 else None
                a, rec = sensor(
                    t,
                    y[:, j],
                    target,
                    prior[:, j],
                    warm,
                    key if key in STRESS else "ideal",
                    motion[j],
                )
                if rec:
                    rows.append(dict(case=c, stress=key, site=n, **rec))
                for k, v in a.items():
                    active[k].append(n)
                    sel[k][:, j] = v
            for k, v in sel.items():
                tag = c + "-" + key + k
                assert v.min() >= 0 and np.isfinite(v).all()
                np.savez_compressed(OUT / (tag + ".npz"), t=target, y=v)
                proof[tag] = dict(hash=digest(v), sites=active[k])
    save("renewal-lock.json", proof)
    pd.DataFrame(rows).to_csv(HERE / "renewal-derivative.csv", index=False)
