"""Test water exchange, loss of memory and partial return in point predictions."""

from background import (
    BANDS,
    HERE,
    L,
    SCR,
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
    results,
    save,
    september,
    signed,
    uniform_filter1d,
)
from contextlib import chdir
from seed_cloud import rt
from coupled import HIST

out = SCR / "displacement"
out.mkdir(exist_ok=True)

from functools import cache


@cache
def route(c):
    if c == "sep18":
        st = september.archived()
        p = json.loads((HERE / "september-cloudzero-forecast.json").read_bytes())[
            "locations"
        ][:43]
    else:
        with chdir(HIST / c):
            st, proof, p, _ = rt.start(c)
    w, _, g, i, j, tr, t = st[:7]
    ix = np.asarray([a[1] for a in p])
    r = np.asarray([a[2] for a in p]) / g.net.length[ix]
    f = w.flow[i - 299 : j + 1, ix].astype(float)
    v = w.volume[i - 299 : j + 1, ix].astype(float)
    d = (f[..., 0] * (1 - r) + f[..., 1] * r) * 300 / v
    sign = np.sign(d[299])
    a = d[300:].cumsum(0)
    path = a[2::3]
    with np.load(SCR / (c + "-motion.npz")) as f:
        travel = f["travel"]
        flip = f["flip"]
        np.testing.assert_array_equal(travel, abs(d[300:]).cumsum(0)[2::3])
        np.testing.assert_array_equal(
            f["net"], np.maximum.accumulate(abs(a), axis=0)[2::3]
        )
        np.testing.assert_array_equal(
            flip, (np.sign(d[300:]) * sign < 0).cumsum(0)[2::3]
        )
    crossed = np.maximum.accumulate(a * sign < 0, axis=0)[2::3]
    back = abs(path) < np.maximum.accumulate(abs(a), axis=0)[2::3]
    return path, travel, flip, back, crossed


def last_wave(u, z):
    h = u[-6:-1] - u[-1]
    slope, intercept = np.polyfit(h, z[-6:-1], 1)
    e = z[-6:-1] - (h * slope + intercept)
    band = max(
        3 * 1.4826 * np.median(abs(e - np.median(e))), 0.03 * abs(intercept), 1.0e-6
    )
    return max(0.0, intercept + np.clip(z[-1] - intercept, -band, band))


def lock(stress):
    stamp = {}
    ledger = []
    for c in dates:
        t, y, names, clock, field = prior_inputs(c, "medtwothirds")
        i = clock[0] - 900
        path, travel, flip, back, cross = route(c)
        use = "ideal" if stress == "spike" else stress
        tag = c + "-" + use + "medtwothirdsimpulse"
        meta = json.loads((HERE / "effect-lock.json").read_bytes())[tag]
        with np.load(results / (tag + ".npz")) as f:
            impulse = f["y"]
            assert digest(impulse) == meta["hash"]
        center = uniform_filter1d(field, 99, axis=0, mode="reflect")
        lead = (clock - i)[:, None] / 3600.0
        a = np.zeros(43)
        b = a.copy()
        amp = a.copy()
        floor = a.copy()
        delta = a.copy()
        active = np.zeros(43, dtype=bool)
        for j in range(43):
            earlier_set = earlier(t, y[:, j], i, use)
            if earlier_set is None:
                continue
            h, z = earlier_set
            if stress == "spike":
                # Disturb both the earlier impulse and the recent background.
                passes = h[-1] - h[-6] <= 2.25
                z[-1] *= 1.3
                if passes:
                    impulse[:, j] = np.maximum(
                        0,
                        field[:, j]
                        + (last_wave(h, z) - field[0, j])
                        * np.exp(-travel[:, j])
                        * np.exp(-lead[:, 0] / 6.2103),
                    )
            active[j] = True
            last = z[h > -25]
            a[j] = last.mean() - center[0, j]
            b[j] = z.mean() - center[0, j]
            floor[j] = 0.03 * max(1.0, last.mean())
            amp[j] = np.hypot(max(np.std(last), np.std(z)), floor[j])
            delta[j] = last_wave(h, z) - field[0, j]
        offset = signed(a, b)
        lockstep = offset * (a - b) > 0
        trend = np.clip(offset, -amp, amp) * lockstep
        small = np.sign(trend) * np.maximum(0.0, abs(trend) - floor)
        cap = np.clip(small, -0.03 * abs(center[0]), 0.03 * abs(center[0]))
        age = -np.expm1(-lead / 6.2103)
        turn = flip > 0
        support = np.maximum(1.0 - abs(path), 0.0)
        gauss = np.exp(-2 * path**2)
        retain = np.exp(-travel)
        cycle = np.exp(-lead / L)
        quarter = cycle**8
        tide = cycle**2
        half = tide**2
        once = lead <= L
        contact = once * turn * support * delta
        options = dict(
            quarters=quarter * trend,
            halves=half * trend,
            tides=tide * trend,
            lunar=cycle * trend,
            turnover=retain * trend,
            exit=(travel < 1.0) * trend,
            turnstop=(~turn) * trend,
            exchange=trend * retain * half,
            overlap=trend * support * cycle,
            smooth=trend * gauss * cycle,
            fade=trend * gauss * retain * cycle,
            negative=-trend * support * turn * cycle,
            zero=trend * support * (~turn) * cycle,
            floor=small * half,
            narrow=cap * half,
            walk=cap * retain,
            narrowpass=cap * retain * half,
            shortpass=small * retain * half,
            returnall=contact,
            returnloss=contact * retain,
            back=contact * back,
            crossing=contact * cross,
            away=contact * (~back),
            none=np.zeros_like(field),
        )
        prediction = {"earlier": impulse}
        for k, x in options.items():
            z = np.maximum(0.0, impulse + age * x)
            np.testing.assert_array_equal(z[:, ~active], field[:, ~active])
            prediction[k] = z
        np.testing.assert_array_equal(prediction["none"], impulse)
        assert (abs(path) <= travel + 1.0e-8).all()
        stamp[c] = dict(
            names=names,
            eligible=active.tolist(),
            checks={k: digest(v) for k, v in prediction.items()},
        )
        for j, n in enumerate(names):
            ledger.append(
                dict(
                    case=c,
                    site=n,
                    member=active[j],
                    trend=trend[j],
                    floor=small[j],
                    cap=cap[j],
                    delta=delta[j],
                    reversed=turn[98, j],
                    crossed=cross[98, j],
                    exchanged=travel[98, j],
                    returning=back[98, j],
                )
            )
        for key, x in prediction.items():
            assert np.isfinite(x).all() and x.min() >= 0
            if stress == "ideal" and c != "sep18":
                np.savez(out / f"{c}-{key}.npz", y=x, t=clock)
        np.savez(out / f"{stress}-{c}.npz", **prediction)
    save("packet-" + stress + ".json", stamp)
    pd.DataFrame(ledger).to_csv(HERE / f"packet-{stress}-terms.csv", index=False)


def study(chk):
    stamp = json.loads((HERE / f"packet-{chk}.json").read_bytes())
    outrows = []
    for c, z in stamp.items():
        h, y, names, base, hold = labels(c)
        assert names == z["names"]
        f = STRESS.get(chk, STRESS["ideal"])[0]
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
    d.to_csv(HERE / f"packet-{chk}-values.csv", index=False, float_format="%.10g")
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
    pd.DataFrame(rows).to_csv(HERE / f"packet-{chk}-summary.csv", index=False)
    if chk == "ideal":
        with patch.object(reg, "SCR", out):
            pair, total = qual(list(a))
        save("packet-qual.json", pair)
        save("packet-skill.json", total)


if __name__ == "__main__":
    for k in ("ideal", "high", "low", "daygap", "late", "spike"):
        lock(k)
    for k in ("ideal", "high", "low", "daygap", "late", "spike"):
        study(k)
