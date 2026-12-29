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
    basis as basis,
    data,
    digest,
    json,
    np,
    pd,
)
from region_review import BANDS, read, qual
from sherman import save
import sys

D = SCR / "protect-probe"
D.mkdir(exist_ok=True)
STRESS = dict(
    ideal=(1.0, 0, 0),
    high=(1.03, 0, 0),
    low=(0.97, 0, 0),
    early=(1.0, -900, 0),
    late=(1.0, 900, 0),
    daygap=(1.0, 0, 86400),
)
STRESS.update(dead=(1.0, 0, 0), twice=(1.0, 0, 0), omit=(1.0, 0, 0), six=(1.0, 0, 0))
from guardpoint import forecast as raw
from guardsep import state


def defend(t, y, target, prior, warm, stress, motion=None):
    origin = target[0] - 900
    f, dt, gap = STRESS[stress]
    s = t + dt
    eligible = np.isfinite(y) & (s > origin - 7 * 86400) & (s <= origin - gap)
    j = np.flatnonzero(eligible)
    if stress == "omit":
        j = j[:-1]
    if (
        len(j) < 72
        or origin - s[j[-1]] > gap + 10800
        or len(np.unique((origin - s[j]) // 3600)) < 0.75 * (168 - gap / 3600)
    ):
        return {}
    v = np.full_like(y, np.nan)
    v[j] = y[j] * f
    if stress == "dead":
        v[j[-1]] = 0.0
    if stress == "twice":
        v[j[-1]] *= 2.0
    if stress == "six":
        v[j[s[j] > origin - 21600]] *= 1.03
    h = (target - origin) / 3600.0
    first = j[-1]
    if (s[first] - s[j[-6]]) > 8100:
        return {}
    ts = (s[j[-6:-1]] - s[first]) / 3600.0
    past = v[j[-6:-1]]
    slope, intercept = np.polyfit(ts, past, 1)
    res = past - (ts * slope + intercept)
    band = max(
        0.03 * abs(intercept),
        3.0 * 1.4826 * np.median(abs(res - np.median(res))),
        1.0e-6,
    )
    observed = v[first]
    final = max(0.0, intercept + np.clip(observed - intercept, -band, band))
    mid = np.median(v[j[s[j] >= s[first] - 3600]])
    original = y.copy()
    # Native stress handling passes the ideal history through exactly once.
    base = raw(t, original, target, prior, None, stress)
    if "localday" not in base:
        return {}

    def replace(value):
        altered = original.copy()
        if stress == "omit":
            altered[np.flatnonzero(eligible)[-1]] = np.nan
        altered[first] = value / f
        if stress == "six":
            altered[j[s[j] > origin - 21600]] *= 1.03
        if stress == "six":
            altered[first] = value
        runstress = (
            stress if stress in ("low", "high", "early", "late", "daygap") else "ideal"
        )
        return raw(t, altered, target, prior, None, runstress).get("localday", prior)

    protected = replace(final)
    uncorrected = base["localday"]
    deviation = uncorrected - prior
    ratio = np.divide(
        deviation,
        observed - prior,
        out=np.zeros_like(prior),
        where=abs(observed - prior) > 1.0e-9,
    )
    last = prior + ratio * (final - prior)
    omit = replace(np.nan) if final != observed else uncorrected
    add = final - prior[0]
    tidal = np.exp(-h / 24.8412)
    short = np.exp(-h / 6.2103)
    result = dict(
        filtered=protected,
        latest=last,
        exclude=omit,
        trailing=replace(mid),
        temporary=prior + (protected - prior) * tidal,
        halfday=prior + (protected - prior) * np.exp(-h / 12.4206),
        weekly=prior + (protected - prior) * np.exp(-h / 168.0),
        additive=prior + add * short,
        identity=prior + 0.0 * add,
    )
    if motion is not None:
        path, distance, rev, amp = motion
        for factor, key in [
            (np.exp(-path), "path"),
            (np.exp(-distance / max(1.0, amp)), "excursion"),
            (rev == 0, "reverse"),
        ]:
            result[key] = prior + factor * (protected - prior)
        result["innovation"] = prior + (rev == 0) * add
    if warm is not None:
        time, prev = warm
        use = j[(s[j] >= time[0]) & (s[j] <= time[-1])]
        if len(np.unique((origin - s[use]) // 3600)) >= 18:
            pos = np.searchsorted(time, s[use])
            assert np.array_equal(time[pos], s[use])
            v[first] = final
            diff = v[use] - prev[pos]
            shared = max(0.0, diff.min()) + min(0.0, diff.max())
            cap = {
                "typical": np.median(abs(diff)),
                "lowlimit": np.quantile(abs(diff), 0.25),
                "scatter": np.median(abs(diff - np.median(diff))),
                "increment": np.median(abs(np.diff(v[use]))),
            }
            for key, m in cap.items():
                result[key] = prior + np.clip(protected - prior, -m, m)
            result["reliable"] = (
                prior + np.sign(shared) * min(abs(add), abs(shared)) * short
                if shared * add > 0
                else prior
            )
    assert np.array_equal(result["identity"], prior)
    return {k: np.maximum(x, 0.0) for k, x in result.items()}


def lock(variants):
    out = {}
    ledger = json.loads((HERE / "point-motion.json").read_bytes())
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
        with np.load(SCR / (c + "-motion.npz")) as m:
            assert ledger[c]["hash"] == {k: digest(x) for k, x in m.items()}
            motion = list(zip(m["travel"].T, m["net"].T, m["flip"].T, m["amp"]))
        for variant in variants:
            with read(c, variant) as p:
                np.testing.assert_array_equal(p["t"], target)
                ref = p["y"]
            for stress in STRESS if variant == "prior" else ["ideal"]:
                keys = "filtered latest exclude trailing temporary halfday weekly additive identity path excursion reverse innovation typical lowlimit scatter increment reliable".split()
                if variant != "prior":
                    keys = "identity filtered temporary excursion reverse".split()
                elif stress not in ("ideal", "daygap", "low", "high", "early", "late"):
                    keys = "filtered latest exclude trailing temporary path excursion reverse".split()
                tags = {k: ref.copy() for k in keys}
                mask = {k: [] for k in keys}
                for j, n in enumerate(names):
                    warm = (tm, prev[:, idx[j]]) if idx[j] < 35 else None
                    result = defend(
                        t, y[:, j], target, ref[:, j], warm, stress, motion[j]
                    )
                    for k, v in result.items():
                        if k not in tags:
                            continue
                        tags[k][:, j] = v
                        mask[k].append(n)
                for k, v in tags.items():
                    assert np.isfinite(v).all() and v.min() >= 0
                    tag = c + "-" + stress + ("" if variant == "prior" else variant) + k
                    np.savez_compressed(D / (tag + ".npz"), t=target, y=v)
                    out[tag] = dict(used=mask[k], hash=digest(v))
    save("protect-freeze.json", out)


def extra():
    t, z, names, clock, p = state()
    tags = {"reference": p}
    coverage = {}
    for j, n in enumerate(names):
        b = defend(t, z[:, j], clock, p[:, j], None, "ideal")
        for k, v in b.items():
            tags.setdefault(k, p.copy())[:, j] = v
            coverage.setdefault(k, []).append(n)
    np.savez(D / "extra.npz", **tags)
    save(
        "protect-extra.json",
        dict(
            coverage=coverage,
            names=names,
            checks={k: digest(v) for k, v in tags.items()},
        ),
    )


def assess():
    stamps = json.loads((HERE / "protect-freeze.json").read_bytes())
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
                if band.startswith("day") or (
                    stress not in ("ideal", "low", "high", "early", "late", "daygap")
                    and band != "whole"
                ):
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
    df.to_csv(HERE / "protect-errors.csv", index=False)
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
    pd.DataFrame(summary).to_csv(HERE / "protect-summary.csv", index=False)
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
    pd.DataFrame(checks).to_csv(HERE / "protect-competition.csv", index=False)
    save("protect-skill.json", totals)

    t, z, names, clock, p = state()
    rec = json.loads((HERE / "protect-extra.json").read_bytes())
    from september import D as S, origin

    meta = json.loads((HERE / "september-cloudzero-forecast.json").read_bytes())
    with np.load(S / "targets.npz") as f:
        tar = np.searchsorted(f["t"], clock)
        np.testing.assert_array_equal(f["t"][tar], clock)
        y = f["truth"][tar][:, meta["index"]]
    h = (clock - origin) / 3600.0

    def last(a):
        ok = a[np.isfinite(a)]
        return ok[-1] if len(ok) else np.nan

    hold = np.array([last(a) for a in z[t >= origin - 21600].T])
    rows = []
    with np.load(D / "extra.npz") as f:
        for k, a in f.items():
            assert digest(a) == rec["checks"][k]
            for band, (l, r) in {
                **BANDS,
                **{"day" + str(i + 1): (24 * i, 24 * i + 24) for i in range(14)},
            }.items():
                for j, n in enumerate(names):
                    m = np.isfinite(y[:, j]) & (h > l) & (h <= r)
                    if m.sum() < 24:
                        continue

                    def rms(v):
                        return np.sqrt(np.mean((v - y[m, j]) ** 2))

                    rows.append(
                        dict(
                            site=n,
                            band=band,
                            arm=k,
                            n=m.sum(),
                            used=n in rec["coverage"].get(k, []),
                            prior=rms(p[m, j]),
                            estimate=rms(a[m, j]),
                            hold=rms(hold[j]),
                        )
                    )
    pd.DataFrame(rows).to_csv(HERE / "protect-extra.csv", index=False)


if __name__ == "__main__":
    if sys.argv[1] == "lock":
        lock(sys.argv[2:])
        extra()
    else:
        assess()
