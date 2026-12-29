"""A point-only replay. The field is never replaced or supplied with verification."""

from renewal import (
    BANDS,
    HERE,
    HIST as HIST,
    SCR,
    STRESS,
    assembly,
    basis,
    data,
    digest,
    json,
    np,
    patch,
    pd,
    qual,
    read,
    reg,
    save,
    sensor as sensor,
    september,
    state,
    sys,
)
from scipy.ndimage import uniform_filter1d

POINT = SCR / "pointwave"
POINT.mkdir(exist_ok=True)
dates = ["aug19", "sep03", "sep18", "oct03", "oct18", "nov02", "nov19"]
L = 24.8412
perturbations = ["ideal", "high", "low", "early", "late", "daygap", "spike", "missing"]


def prior_inputs(c, arm):
    if c == "sep18":
        t, z, names, clock, p = state()
        if arm != "prior":
            with np.load(september.D / (arm + "-prediction.npz")) as f:
                pred = f["forecast"]
                assert (
                    digest(pred)
                    == json.loads(
                        (HERE / f"september-{arm}-forecast.json").read_bytes()
                    )["digest"]
                )
                p = pred[:, :43]
    else:
        t, z, names, clock = data(c)
        with read(c, arm) as f:
            np.testing.assert_array_equal(f["t"], clock)
            p = f["y"]
    assert t[-1] + 900 == clock[0] and len(names) == 43
    return t, z, names, clock, p


def labels(c):
    if c != "sep18":
        h, y, hold, names, p = assembly(c, [])
        return h, y, names, p["prior"], hold
    t, z, names, clock, base = state()
    with np.load(september.D / "targets.npz") as f:
        index = json.loads((HERE / "september-cloudzero-forecast.json").read_bytes())[
            "index"
        ]
        pos = np.searchsorted(f["t"], clock)
        np.testing.assert_array_equal(f["t"][pos], clock)
        y = f["truth"][pos][:, index]
    recent = z[t >= september.origin - 21600]

    def last(v):
        a = v[np.isfinite(v)]
        return a[-1] if len(a) else np.nan

    return (
        (clock - september.origin) / 3600.0,
        y,
        names,
        base,
        np.array([last(v) for v in recent.T]),
    )


def earlier(t, y, origin, key):
    f, dt, gap = STRESS.get(key, (1.0, 0.0, 0))
    ts = t + dt
    ok = (ts <= origin - gap) & (ts > origin - 7 * 86400) & np.isfinite(y)
    ids = np.flatnonzero(ok)
    if key == "missing":
        ids = ids[:-1]
    if len(ids) == 0:
        return
    pre = ts[ids]
    z = y[ids] * f
    if key == "spike":
        z[-1] *= 1.3
    if len(np.unique((origin - pre) // 3600)) < 126 or pre.max() < origin - 10800:
        return
    assert pre.max() <= origin
    return (pre - origin) / 3600.0, z


def fingerprints(t, y, origin, target, field, key):
    series = earlier(t, y, origin, key)
    if series is None:
        return {}, 0.0
    b, z = series
    h = (target - origin) / 3600
    fitted = []
    for i in range(6):
        ok = (b <= -i * L) & (b > -(i + 1) * L)
        if len(np.unique(np.floor(-b[ok]))) < 18:
            continue
        x = basis(b[ok], L)
        beta, _, rank, _ = np.linalg.lstsq(x, z[ok], rcond=None)
        if rank == 5:
            fitted.append((i, beta))
    if len(fitted) < 4 or fitted[0][0] != 0:
        return {}, 0.0
    epochs, values = zip(*fitted)
    v = np.asarray(values)
    mean = v.mean(axis=0)
    variance = np.var(v, axis=0, ddof=1) / len(v)
    gain = np.maximum(0.0, 1.0 - variance / np.maximum(mean**2, 1.0e-12))
    repeat = basis(h, L)[:, 1:] @ (mean * gain)[1:]
    last = z[b > -25].mean()
    median = np.median(v[:, 0])
    week = z.mean()
    slope = np.median(
        [
            (v[i, 0] - v[j, 0]) / (epochs[j] - epochs[i])
            for i in range(len(v))
            for j in range(i + 1, len(v))
        ]
    )
    var = np.var(v[:, 0])
    noise = np.median(np.diff(v[:, 0]) ** 2) / 2.0 + (0.03 * last) ** 2
    rho = max(0.0, var - noise) / max(var, 1.0e-12)
    slow = median + rho * (last - median)
    robust = last + repeat
    spring = last + slope * np.minimum(1.0, h / L) + repeat
    # New water with a concentration different from a simple held value.
    # Background here uses only predictions, never observations after issue.
    base = uniform_filter1d(field, size=99, mode="reflect")
    delta = base - base[0]
    shape = field - base
    adjust = np.clip(z[-1], z[-6:-1].min(), z[-6:-1].max()) - robust[0]
    harmonic = basis(h, L) @ np.linalg.lstsq(basis(b, L), z, rcond=None)[0]
    mult = base / max(base[0], 1.0e-9)
    assert abs(delta[0]) < 1.0e-7 and abs((base + shape) - field).max() < 1.0e-6
    floor = min(np.quantile(z, 0.1), base[0] * 0.9)
    scaled = floor + (last - floor) * (base - floor) / max(base[0] - floor, 1.0e-9)
    out = dict(
        held=h * 0 + z[-1],
        week=h * 0 + week,
        day=h * 0 + last,
        lunar=np.clip(harmonic, z.min(), z.max()),
        clarity=robust,
        dual=slow + repeat,
        typical=median + repeat,
        spring=spring,
        first=robust + adjust * np.exp(-h / 6.2103),
        field=field,
        anchor=last + delta + shape,
        wanchor=week + delta + shape,
        relative=last * mult + shape,
        lowwater=scaled + shape,
        localtide=base + repeat,
        localmean=last + shape,
        rate=last + rho * delta + shape,
        inverse=last + (1.0 - rho) * delta + shape,
        localrate=robust + rho * delta,
        even=0.5 * (field + robust),
    )
    return {k: np.maximum(0.0, a) for k, a in out.items()}, max(
        1.0, np.sqrt(np.mean(z * z))
    )


def initials(c, key):
    t, z, names, target, base = prior_inputs(c, "prior")
    origin = target[0] - 900
    table = {}
    scales = np.zeros(43)
    for j, n in enumerate(names):
        pred, scales[j] = fingerprints(t, z[:, j], origin, target, base[:, j], key)
        for k, a in pred.items():
            if k not in table:
                table[k] = base.copy()
            table[k][:, j] = a
    if not table:
        assert not np.any(scales)
        table = {
            k: base.copy()
            for k in "held week day lunar clarity dual typical spring first field anchor wanchor relative lowwater localtide localmean rate inverse localrate even".split()
        }
    return origin, target, table, scales, names, base


def freeze(stress):
    # Finish every launch before allowing its observations to become labels.
    # No result from the current launch can enter an estimate of its weights.
    prev = []
    _records = {}
    states = {}
    for c in dates:
        i, t, a, scale, names, base = initials(c, stress)
        eligible = scale > 0.0
        good = []
        for d in prev:
            if states[d]["end"] > i:
                continue
            h, y, n, hyd, _ = labels(d)
            assert n == names and states[d]["origin"] + round(3600 * h.max()) <= i
            q = states[d]
            with np.load(POINT / f"{stress}-{d}.npz") as f:
                local = f["clarity"]
                assert digest(local) == q["digests"]["clarity"]
            b = hyd - local
            w = (np.isfinite(y)) & (np.array(q["scale"]) > 0)[None, :]
            N = w.sum(0)
            r = np.where(
                N >= 24,
                1.0 / np.maximum(N, 1) / np.maximum(np.array(q["scale"]) ** 2, 1.0),
                0.0,
            )
            good.append(
                (
                    d,
                    np.where(w, (y - local) * b, 0.0).sum(0) * r,
                    (w * b * b).sum(0) * r,
                )
            )
        num = np.sum([q[1] for q in good], axis=0) if good else np.zeros(43)
        den = np.sum([q[2] for q in good], axis=0) if good else np.zeros(43)

        def frac(a, b):
            return np.clip(
                np.divide(a, b, out=np.full(np.shape(a), 0.5), where=b > 1.0e-12),
                0.0,
                1.0,
            )

        coeff = dict(
            globalmix=np.full(43, float(frac(num.sum(), den.sum()))),
            neighbormix=frac(num.sum() - num, den.sum() - den),
            selfmix=frac(num, den),
        )
        for k, v in coeff.items():
            a[k] = np.where(eligible, a["clarity"] + (base - a["clarity"]) * v, base)
        for key, y in a.items():
            assert np.isfinite(y).all() and (y >= 0).all()
            np.testing.assert_array_equal(y[:, ~eligible], base[:, ~eligible])
        np.testing.assert_array_equal(base, a["field"])
        np.savez(POINT / f"{stress}-{c}.npz", **a)
        if stress == "ideal" and c != "sep18":
            for key, y in a.items():
                np.savez(POINT / f"{c}-{key}.npz", t=t, y=y)
        states[c] = dict(
            origin=int(i),
            end=int(t[-1]),
            scale=scale.tolist(),
            sites=names,
            training=[g[0] for g in good],
            weights={k: v.tolist() for k, v in coeff.items()},
            digests={k: digest(v) for k, v in a.items()},
        )
        prev.append(c)
    save(f"pointwave-{stress}.json", states)


def score(stress):
    meta = json.loads((HERE / f"pointwave-{stress}.json").read_bytes())
    rec = []
    for c in dates:
        h, y, names, base, hold = labels(c)
        m = meta[c]
        assert m["sites"] == names
        with np.load(POINT / f"{stress}-{c}.npz") as f:
            pred = {k: f[k] for k in m["digests"]}
        for k, a in pred.items():
            assert digest(a) == m["digests"][k]
        np.testing.assert_array_equal(base, pred["field"])
        for band, (l, r) in {**BANDS, "first5": (0, 120), "tail": (312, 336)}.items():
            ix = (h > l) & (h <= r)
            w = y[ix]
            N = np.isfinite(w).sum(0)

            def rms(a):
                return np.sqrt(np.nansum((w - a) ** 2, 0) / np.maximum(1, N))

            results = {k: rms(a[ix]) for k, a in pred.items()}
            keep = np.where(np.isfinite(hold), rms(hold), np.nan)
            for j in np.flatnonzero(N >= 24):
                rec.append(
                    dict(
                        case=c,
                        band=band,
                        site=names[j],
                        n=N[j],
                        left=2 <= j < 10,
                        active=m["scale"][j] > 0.0,
                        hold=keep[j],
                        **{k: v[j] for k, v in results.items()},
                    )
                )
    frame = pd.DataFrame(rec)
    frame.to_csv(HERE / f"pointwave-{stress}.csv", index=False)
    totals = []
    for band, g in frame.groupby("band"):
        for sample, u in [
            ("all", g[g.case != "sep18"]),
            ("active", g[(g.case != "sep18") & g.active]),
            ("omit", g[(g.case != "sep18") & g.left]),
            ("extra", g[g.case == "sep18"]),
        ]:
            if u.empty:
                continue
            for key in pred:
                x = u[key] - u.field

                def remove(k):
                    v = x.groupby(u[k]).agg(["size", "sum"])
                    return (
                        ((x.sum() - v["sum"]) / (len(u) - v["size"])).max()
                        if len(v) > 1
                        else np.nan
                    )

                totals.append(
                    dict(
                        band=band,
                        sample=sample,
                        key=key,
                        n=len(x),
                        active=u.active.sum(),
                        before=u.field.mean(),
                        after=u[key].mean(),
                        wins=(x < 0).sum(),
                        better=(u[key] < u.hold).sum(),
                        matched=u.hold.notna().sum(),
                        hold=u.hold.mean(),
                        median=100 * (x / u.field).median(),
                        loss=(x > 0.05 * u.field).sum(),
                        maxpct=100 * (x / u.field).max(),
                        worst=u.site.loc[x.idxmax()],
                        leave_date=remove("case"),
                        leave_site=remove("site"),
                    )
                )
    pd.DataFrame(totals).to_csv(HERE / f"wave-{stress}-summary.csv", index=False)
    if stress == "ideal":
        with patch.object(reg, "SCR", POINT):
            matches, totals = qual(list(pred))
        save("wave-qual.json", matches)
        save("wave-skill.json", totals)


def coverage():
    meta = json.loads((HERE / "pointwave-ideal.json").read_bytes())
    rows = []
    _failures = []
    for c, m in meta.items():
        if not m["training"]:
            continue
        h, y, names, base, hold = labels(c)
        with np.load(POINT / f"ideal-{c}.npz") as f:
            a = {
                k: f[k]
                for k in (
                    "field",
                    "clarity",
                    "localtide",
                    "selfmix",
                    "globalmix",
                    "neighbormix",
                    "rate",
                )
            }
        for k, pred in a.items():
            assert digest(pred) == m["digests"][k]
            pool = []
            for d in m["training"]:
                assert meta[d]["end"] <= m["origin"]
                hx, truth, ns, *_ = labels(d)
                assert ns == names
                with np.load(POINT / f"ideal-{d}.npz") as f:
                    old = f[k]
                assert digest(old) == meta[d]["digests"][k]
                pool.append(
                    (
                        hx,
                        abs(truth - old) / np.maximum(meta[d]["scale"], 1.0),
                        np.array(meta[d]["scale"]) > 0.0,
                    )
                )
            for day in range(14):
                clock = lambda times: (times > day * 24) & (times <= (day + 1) * 24)
                archive = []
                for hx, err, good in pool:
                    for j in np.flatnonzero(good):
                        e = err[clock(hx), j]
                        e = e[np.isfinite(e)]
                        if len(e) >= 24:
                            archive.append((j, np.sort(e)))
                if not archive:
                    continue
                # The same number of quantile representatives per launch-site.
                v = np.array(
                    [np.quantile(e, (np.arange(101) + 0.5) / 101) for j, e in archive]
                )
                ids = np.array([j for j, e in archive])
                for j, n in enumerate(names):
                    if not m["scale"][j]:
                        continue
                    z = y[clock(h), j]
                    est = pred[clock(h), j]
                    ok = np.isfinite(z)
                    if ok.sum() < 24:
                        continue
                    for remove in [False, True]:
                        use = ids != j if remove else ids >= 0
                        if not np.any(use):
                            continue
                        b = np.quantile(v[use], 0.8) * m["scale"][j]
                        inside = abs((est - z)[ok]) <= b
                        rows.append(
                            dict(
                                case=c,
                                day=day + 1,
                                site=n,
                                key=k,
                                omit=remove,
                                training=use.sum(),
                                n=ok.sum(),
                                covered=inside.sum(),
                                coverage=inside.mean(),
                                radius=b,
                            )
                        )
    f = pd.DataFrame(rows)
    for k, v in f.groupby("key"):
        v.to_csv(HERE / f"wave-interval-{k}.csv", index=False)
    f.groupby(["key", "day", "omit"], as_index=False).agg(
        n=("case", "size"),
        coverage=("coverage", "mean"),
        median_radius=("radius", "median"),
    ).to_csv(HERE / "wave-intervals.csv", index=False)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "coverage":
        coverage()
    else:
        for k in sys.argv[2:]:
            assert k in perturbations
            (freeze if mode == "freeze" else score)(k)
            print(mode, k, flush=True)
