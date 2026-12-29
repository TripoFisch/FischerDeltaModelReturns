"""What would the instrument read? No mixing code, increments, or field writes.

Historical water inputs are known in retrospect. Freeze predictions before
pairing observations. The seven-day predictor sees no other station and the
eight independently omitted stations never supply the hydraulic forecast.
"""

from past_only import (
    CASES,
    HERE,
    HIST,
    SCR,
    assembly,
    basis,
    data,
    digest,
    json,
    np,
    pd,
)
from region_review import BANDS, read, qual
from sherman import save
import sys

D = SCR / "local-probe"
D.mkdir(exist_ok=True)
STRESS = dict(
    ideal=(1.0, 0, 0),
    high=(1.03, 0, 0),
    low=(0.97, 0, 0),
    early=(1.0, -900, 0),
    late=(1.0, 900, 0),
    daygap=(1.0, 0, 86400),
)


def box(x):
    # 101 points: both ends of the 25-hour window. Half-weight endpoints
    # when the whole window is available. Truncate at the ends.
    kernel = np.r_[0.5, np.ones(99), 0.5]
    return np.convolve(x, kernel, "same") / np.convolve(np.ones_like(x), kernel, "same")


def forecast(t, y, target, prior, warm, stress):
    f, dt, gap = STRESS[stress]
    origin = target[0] - 900
    assert t[-1] == origin
    # A delayed clock cannot admit postlaunch data. Rerun the coverage
    # requirement to the last time allowed under the day-gap challenge.
    s = t + dt
    ok = np.isfinite(y) & (s > origin - 7 * 86400) & (s <= origin - gap)
    before = origin - s[ok]
    if (
        not len(before)
        or before[-1] > gap + 10800
        or len(np.unique(before // 3600)) < 0.75 * (168 - gap / 3600)
    ):
        return {}
    z = y[ok] * f
    h = (target - origin) / 3600.0
    earlier = -before / 3600.0
    a = basis(earlier, 24.8412)
    beta, _, rank, _ = np.linalg.lstsq(a, z, rcond=None)
    assert rank == 5
    phase = basis(h, 24.8412)
    wave = phase[:, 1:] @ beta[1:]
    last = earlier > -(gap / 3600 + 25)
    daily = z[last].mean()
    d = box(prior)
    rise = np.exp(-h / 72.0)
    loc = daily + wave * rise
    hold = np.full_like(prior, z[-1])
    thermal = a[:, 1:] @ beta[1:]
    days = before // 86400
    coarse = [(z - thermal)[days == k].mean() for k in np.unique(days)]
    ratio = np.var(thermal) / max(1e-12, np.var(thermal) + np.var(coarse))

    def mix(s):
        return prior * s + z[-1] * (1 - s)

    diff = z[-1] - prior[0]
    amp = np.quantile(z, 0.9) - np.quantile(z, 0.1)
    result = dict(
        smooth=d,
        station=d + wave,
        principal=d + phase[:, 3:] @ beta[3:],
        damped=d + wave * rise,
        later=d + basis(h - 0.25, 24.8412)[:, 1:] @ beta[1:],
        firstmean=prior + (daily - prior[h <= 25].mean()),
        mobile=mix(ratio),
        quiet=mix(1.0 - ratio),
        half=mix(0.5),
        single=mix(1.0 - np.exp(-h / 12.4206)),
        seven=mix(1.0 - np.exp(-h / 168.0)),
        center=np.median([prior, hold, loc], axis=0),
        clipped=prior + np.clip(diff, -amp, amp) * rise,
    )
    if warm is not None:
        tp, v = warm
        loc = np.searchsorted(tp, s[ok])
        keep = (loc < len(tp)) & (s[ok] >= tp[0])
        if len(np.unique(before[keep] // 3600)) >= 18:
            np.testing.assert_array_equal(tp[loc[keep]], s[ok][keep])
            expected = v[loc[keep]]
            delta = z[keep] - expected
            correction = delta.mean()
            mult = np.clip(z[keep].mean() / max(expected.mean(), 1.0), 0.0, 2.0)
            # Both the whole earlier tide and each 6.2 h phase block
            # must point in the same direction.
            bins = np.minimum(3, (before[keep] / (25 * 900)).astype(int))
            shared = np.array(
                [
                    delta[bins == k].mean() if np.any(bins == k) else 0.0
                    for k in range(4)
                ]
            )
            common = max(0.0, shared.min()) + min(0.0, shared.max())
            result.update(
                offset=prior + correction,
                scale=prior * mult,
                agreement=prior + common,
                one=prior + correction * np.exp(-h / 24.0),
                long=prior + correction * np.exp(-h / 168.0),
            )
    return {k: np.maximum(v, 0.0) for k, v in result.items()}


def lock():
    out = {}
    for c in CASES:
        t, y, names, target = data(c)
        meta = json.loads((HIST / c / (c + "-warm.json")).read_bytes())
        idx = [
            meta["names"].index(
                {"OH4": "Old R at Highway 4", "VCU": "Victoria Canal near Byron"}.get(
                    n, n
                )
            )
            for n in names
        ]
        assert sorted(idx) == list(range(43)) and idx[2:10] == list(range(35, 43))
        with np.load(SCR / (c + "-prelocation.npz")) as a:
            tm, prev = a["t"], a["points"]
        np.testing.assert_array_equal(tm, t[-301:])
        with read(c, "prior") as p:
            np.testing.assert_array_equal(p["t"], target)
            ref = p["y"]
        for stress in STRESS:
            tags = {}
            mask = {}
            for j, n in enumerate(names):
                warm = (tm, prev[:, idx[j]]) if idx[j] < 35 else None
                result = forecast(t, y[:, j], target, ref[:, j], warm, stress)
                for k, v in result.items():
                    tags.setdefault(k, ref.copy())[:, j] = v
                    mask.setdefault(k, []).append(n)
            for k in ("offset", "scale", "agreement", "one", "long"):
                tags.setdefault(k, ref.copy())
                mask.setdefault(k, [])
            for k, v in tags.items():
                assert np.isfinite(v).all() and v.min() >= 0
                np.savez_compressed(D / (c + "-" + stress + k + ".npz"), t=target, y=v)
                out[c + "-" + stress + k] = dict(used=mask[k], hash=digest(v))
    save("meter-freeze.json", out)


def assess():
    stamps = json.loads((HERE / "meter-freeze.json").read_bytes())
    rows = []
    daily = {
        **BANDS,
        "first5": (0, 120),
        **{f"day{j}": (24 * (j - 1), 24 * j) for j in range(1, 15)},
    }
    for c in CASES:
        h, y, held, sites, z = assembly(c, [])
        ref = z["prior"]
        for k, item in stamps.items():
            case, method = k.split("-")
            if c != case:
                continue
            stress = next(s for s in STRESS if method.startswith(s))
            arm = method[len(stress) :]
            with np.load(D / (k + ".npz")) as f:
                forecast = f["y"]
            assert item["hash"] == digest(forecast)
            active = np.array([s in item["used"] for s in sites])
            for band, (lo, hi) in daily.items():
                if stress != "ideal" and band.startswith("day"):
                    continue
                ok = np.isfinite(y) & ((h > lo) & (h <= hi))[:, None]
                n = ok.sum(0)
                rms = lambda a: np.sqrt(
                    np.where(ok, (a - y) ** 2, 0.0).sum(0) / np.maximum(n, 1)
                )
                r, e, b = map(rms, [ref, forecast, held])
                for j in np.flatnonzero(n >= 24):
                    rows.append(
                        dict(
                            case=c,
                            site=sites[j],
                            stress=stress,
                            arm=arm,
                            used=active[j],
                            n=n[j],
                            band=band,
                            omitted=2 <= j < 10,
                            prior=r[j],
                            estimate=e[j],
                            hold=b[j],
                        )
                    )
    df = pd.DataFrame(rows)
    df.to_csv(HERE / "meter-errors.csv", index=False)
    summary = []
    for (s, k, band), a in df.groupby(["stress", "arm", "band"]):
        q = a[a.used]
        for label, v in [("all", a), ("supported", q), ("blind", q[q.omitted])]:
            if v.empty:
                continue
            d = v.estimate - v.prior

            def remove(key):
                if len(v[key].unique()) < 2:
                    return np.nan
                g = v.groupby(key)
                return (
                    (d.sum() - (g.estimate.sum() - g.prior.sum())) / (len(d) - g.size())
                ).max()

            summary.append(
                dict(
                    stress=s,
                    arm=k,
                    band=band,
                    scope=label,
                    pairs=len(v),
                    active=v.used.sum(),
                    before=v.prior.mean(),
                    after=v.estimate.mean(),
                    hold=v.hold.mean(),
                    mean=100 * (d / v.prior).mean(),
                    median=100 * (d / v.prior).median(),
                    wins=(d < 0).sum(),
                    prev=(v.prior < v.hold).sum(),
                    now=(v.estimate < v.hold).sum(),
                    nhold=v.hold.notna().sum(),
                    loss=(d > 0.05 * v.prior).sum(),
                    maximum=d.max(),
                    site=v.loc[d.idxmax(), "site"],
                    delete_day=remove("case"),
                    delete_meter=remove("site"),
                )
            )
    pd.DataFrame(summary).to_csv(HERE / "meter-summary.csv", index=False)
    from unittest.mock import patch
    import region_review as reg

    with patch.object(reg, "SCR", D):
        arms = ["ideal" + k for k in sorted(df.arm.unique())]
        paired, totals = qual(arms)
    checks = []
    for c, data0 in paired["pairs"].items():
        for b, x in data0.items():
            for n, cell in x.items():
                if n == reg.EMM:
                    continue
                for k in arms:
                    checks.append(
                        dict(
                            case=c,
                            site=n,
                            band=b,
                            arm=k[5:],
                            n=cell["n"],
                            strict=reg.SHORT[n]
                            not in ("Port Chicago", "Prisoners Point"),
                            active=n in stamps[c + "-" + k]["used"],
                            other=cell["qual"]["rmse"],
                            before=cell["prior"]["rmse"],
                            after=cell[k]["rmse"],
                        )
                    )
    pd.DataFrame(checks).to_csv(HERE / "meter-competition.csv", index=False)
    save("meter-skill.json", totals)


if __name__ == "__main__":
    if sys.argv[1] == "lock":
        lock()
    else:
        assess()
