"""Can a stable background estimate preserve a changing tidal signal?"""

from pointwave import (
    BANDS,
    L as L,
    STRESS,
    basis as basis,
    dates,
    digest,
    earlier,
    json,
    labels,
    np,
    patch,
    pd,
    prior_inputs,
    qual,
    reg,
    save,
    september as september,
)
from itertools import combinations
from scipy.ndimage import uniform_filter1d
from sherman import HERE, SCR
from effect_clock import results

out = SCR / "background"
out.mkdir(exist_ok=True)


def partners(series, names):
    # Complete hours only. The last three days are untouched by the pair search.
    day = np.full((len(names), 168), np.nan)
    for j, item in enumerate(series):
        if item is None:
            continue
        b, z = item
        ix = np.clip(np.ceil(b).astype(int) + 167, 0, 167)
        for k in np.unique(ix):
            day[j, k] = np.median(z[ix == k])
    leave = [[] for _ in names]
    edges = []

    def corr(i, j, start, end):
        r, s = day[[i, j], start:end]
        ok = np.isfinite(r + s)
        if ok.sum() < (end - start) * 0.75:
            return 0.0
        x, y = r[ok], s[ok]
        if min(np.std(x), np.std(y)) <= 0:
            return 0.0
        return np.corrcoef(x, y)[1, 0]

    for i, j in combinations(range(len(names)), 2):
        r = corr(i, j, 0, 96)
        if r < 0.75:
            continue
        held = corr(i, j, 96, 168)
        edges.append(dict(a=names[i], b=names[j], r=r, check=held))
        if held > 0.5:
            leave[i].append(j)
            leave[j].append(i)
    return leave, edges


def signed(a, b):
    return np.sign(a) * np.where(a * b > 0.0, np.minimum(abs(a), abs(b)), 0.0)


def lock(stress):
    stamp = {}
    ledger = []
    for c in dates:
        t, y, names, clock, field = prior_inputs(c, "medtwothirds")
        # Run the impulse on the input perturbation too. The underlying
        # starting field is unaltered and must still be labeled conditional.
        tag = c + "-" + stress + "medtwothirdsimpulse"
        meta = json.loads((HERE / "effect-lock.json").read_bytes())[tag]
        with np.load(results / (tag + ".npz")) as f:
            impulse = f["y"]
            assert digest(impulse) == meta["hash"]
        i = clock[0] - 900
        earlier_set = [earlier(t, y[:, j], i, stress) for j in range(43)]
        near, edges = partners(earlier_set, names)
        center = uniform_filter1d(field, 99, axis=0, mode="reflect")
        lead = (clock - i)[:, None] / 3600.0
        change = center - center[0]
        a = np.zeros(43)
        scale = np.ones(43)
        b = np.zeros(43)
        noisy = np.ones(43)
        active = np.array([x is not None for x in earlier_set])
        for j, series in enumerate(earlier_set):
            if series is None:
                continue
            u, z = series
            last = z[u > -25]
            recent = last.mean()
            week = z.mean()
            a[j] = recent - center[0, j]
            b[j] = week - center[0, j]
            scale[j] = max(1.0, recent)
            noisy[j] = np.hypot(max(np.std(last), np.std(z)), 0.03 * scale[j])
        offset = signed(a, b)
        clamp = np.clip(offset, -noisy, noisy)
        shared = np.zeros_like(a)
        include = shared.copy()
        shared2 = shared.copy()
        for j, p in enumerate(near):
            if len(p) < 2 or not active[j]:
                continue
            others = scale[j] * np.median(offset[p] / scale[p])
            shared[j] = signed(others, offset[j])
            v = p + [j]
            include[j] = signed(scale[j] * np.median(offset[v] / scale[v]), offset[j])
            shared2[j] = signed(others, clamp[j])
        trend = np.sign(a - b)
        moved = abs(change) / noisy
        peak = np.maximum.accumulate(moved, axis=0)
        rates = 1 / (1 + peak**2)
        assert np.allclose(change[0], 0) and np.isfinite(peak).all()
        age = -np.expm1(-lead / 6.2103)
        options = dict(
            bounded=clamp,
            agree=offset,
            trend=clamp * (offset * trend > 0),
            partner=shared,
            partners=include,
            capped=shared2,
            inverted=-shared,
            restore=a,
            stock=offset * rates,
            attenuate=offset * np.exp(-peak),
            halfvalue=offset * 0.5,
            refresh=clamp * rates,
            cycle=offset * np.exp(-lead / 24.8412),
            fortnight=offset * np.exp(-lead / 336),
            live=clamp / (1 + moved * moved),
        )
        prediction = {"base": field, "earlier": impulse}
        for k, v in options.items():
            z = np.maximum(0.0, impulse + age * v)
            np.testing.assert_array_equal(z[:, ~active], field[:, ~active])
            prediction[k] = z
        for key, x in prediction.items():
            assert np.isfinite(x).all() and x.min() >= 0
            if stress == "ideal" and c != "sep18":
                np.savez(out / f"{c}-{key}.npz", y=x, t=clock)
        np.savez(out / f"{stress}-{c}.npz", **prediction)
        stamp[c] = dict(
            names=names,
            links=edges,
            eligible=active.tolist(),
            peers=near,
            checks={k: digest(v) for k, v in prediction.items()},
        )
        for j, n in enumerate(names):
            ledger.append(
                dict(
                    case=c,
                    site=n,
                    count=len(near[j]),
                    available=active[j],
                    day=a[j],
                    week=b[j],
                    agreement=offset[j],
                    bounded=clamp[j],
                    partner=shared[j],
                    sigma=noisy[j],
                    range=peak[-1, j],
                )
            )
    save("background-" + stress + ".json", stamp)
    pd.DataFrame(ledger).to_csv(HERE / f"background-{stress}-terms.csv", index=False)


def study(chk):
    stamp = json.loads((HERE / f"background-{chk}.json").read_bytes())
    outrows = []
    for c, z in stamp.items():
        h, y, names, base, hold = labels(c)
        assert names == z["names"]
        f = STRESS[chk][0]
        y = f * y
        with np.load(out / f"{chk}-{c}.npz") as b:
            a = dict(b.items())
        assert {k: digest(v) for k, v in a.items()} == z["checks"]
        # Coherent gain uses the same scale on the held value as on the targets.
        allseries = dict(a, prior=base, hold=np.broadcast_to(f * hold, base.shape))
        for band, (l, r) in {**BANDS, "five": (0.0, 120.0)}.items():
            keep = (h > l) & (h <= r)
            ok = np.isfinite(y) & keep[:, None]
            count = ok.sum(0)
            vals = {}
            for k, x in allseries.items():
                d = np.where(ok, x - y, 0.0)
                sq = (d * d).sum(0)
                _parts = []
                m = []
                for j in range(0, len(h), 100):
                    b = slice(j, j + 100)
                    m.append(d[b].sum(0) ** 2 / np.maximum(1, ok[b].sum(0)))
                bg = np.sum(m, axis=0)
                vals[k] = (
                    np.sqrt(sq / np.maximum(count, 1)),
                    bg / np.maximum(count, 1),
                    (sq - bg) / np.maximum(count, 1),
                )
            for j in np.flatnonzero(count >= 24):
                for k in a:
                    s, u, v = vals[k]
                    outrows.append(
                        dict(
                            case=c,
                            site=names[j],
                            band=band,
                            n=count[j],
                            omit=2 <= j < 10,
                            key=k,
                            rmse=s[j],
                            baseline=vals["prior"][0][j],
                            before=vals["earlier"][0][j],
                            hold=vals["hold"][0][j],
                            background=u[j] - vals["earlier"][1][j],
                            tide=v[j] - vals["earlier"][2][j],
                        )
                    )
    d = pd.DataFrame(outrows)
    d.to_csv(HERE / f"background-{chk}-values.csv", index=False, float_format="%.10g")
    rows = []
    for (band, k), p0 in d.groupby(["band", "key"]):
        for scope, r in [
            ("new", p0[p0.case == "sep18"]),
            ("original", p0[p0.case != "sep18"]),
            ("blind", p0[(p0.case != "sep18") & p0.omit]),
        ]:
            s = r.rmse
            pct = 100 * (s / r.baseline - 1)

            def omit(key):
                b = (s - r.baseline).groupby(r[key]).agg(["sum", "size"])
                if len(b) > 1:
                    return (
                        ((s - r.baseline).sum() - b["sum"]) / (len(s) - b["size"])
                    ).max()

            rows.append(
                dict(
                    scope=scope,
                    key=k,
                    band=band,
                    n=len(r),
                    rmse=s.mean(),
                    before=r.before.mean(),
                    release=r.baseline.mean(),
                    wins=(s < r.baseline).sum(),
                    changes=(s != r.before).sum(),
                    better=(s < r.hold).sum(),
                    holds=r.hold.notna().sum(),
                    loss=(pct > 5).sum(),
                    vsclock=(s > 1.05 * r.before).sum(),
                    high=pct.max(),
                    extreme=r.site.loc[pct.idxmax()],
                    omitdate=omit("case"),
                    omitsite=omit("site"),
                    background=r.background.mean(),
                    tide=r.tide.mean(),
                )
            )
    pd.DataFrame(rows).to_csv(HERE / f"background-{chk}-summary.csv", index=False)
    if chk == "ideal":
        with patch.object(reg, "SCR", out):
            pair, total = qual(list(a))
        save("background-qual.json", pair)
        save("background-skill.json", total)


if __name__ == "__main__":
    for k in ("ideal", "high", "low", "daygap"):
        lock(k)
    for k in ("ideal", "high", "low", "daygap"):
        study(k)
