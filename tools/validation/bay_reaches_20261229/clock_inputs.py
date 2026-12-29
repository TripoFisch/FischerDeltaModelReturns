"""Untuned rapid river predictions. NO later conditions in an input vector."""

from lunar import (
    DAY,
    DETAILED,
    HERE,
    PERIODS as PERIODS,
    SCR,
    SITES,
    assemble,
    basis,
    center,
    datetime,
    estimates,
    fit,
    fit_ok,
    json,
    np,
    pd,
    read,
    sys,
    timezone,
    vector,
)
from sherman import save
from datetime import timedelta
from collect_meters import get
from meter_ec import digest

folder = SCR / "reserveclock"
folder.mkdir(exist_ok=True)
years = (2019, 2021)


def grab(y):
    assert y in years
    dst = HERE / f"flow-earlier-{y}.json"
    rows = json.loads(dst.read_text()) if dst.exists() else {}
    for m in (3, 8):
        start = datetime(y, m, 1, tzinfo=timezone.utc).date()
        for site in SITES:
            tag = f"{m}-{site}"
            if tag in rows:
                continue
            r = get(site, start - timedelta(days=30), start + timedelta(days=15))
            rows[tag] = r
            dst.write_text(json.dumps(rows, indent=1) + "\n")
    assert len(rows) == 26


def modes(a, past, h, b):
    # Preserve inter-mode interference for a prediction made at this clock.
    er = past - center(past)
    ok = np.isfinite(er)
    mat = basis(a[ok], DETAILED)
    right = basis(h, DETAILED)
    u, w, v = np.linalg.svd(mat, full_matrices=False)
    fac = (u.T @ er[ok]) / w
    z = {}
    for k, g in [
        ("sv", np.minimum(1.0, w / (0.5 * np.sqrt(len(mat))))),
        ("mild", w * w / (w * w + 0.01 * len(mat))),
        ("hard", w * w / (w * w + 0.25 * len(mat))),
    ]:
        z[k] = right @ (v.T @ (g * fac))
    stable = [DETAILED[i] for i in [0, 1, 2, 3, 4, 6]]
    z["short"] = basis(h, stable) @ fit(past, a, stable)
    phase = basis(a, DETAILED) @ b
    z["full"] = right @ b
    return z, phase


def generate(x, future):
    earlier, _ = estimates(x, future)
    base = earlier["clock21"]
    quarter = base + 0.25 * (earlier.get("astro28", base) - base)
    res = {
        "clock": base,
        "quarter": quarter,
        "steady": earlier["steady"],
        "mean": earlier["mean"],
    }
    out = {}
    seen = {}
    if "astro28" not in earlier:
        return res, out, seen
    v = x[-28 * DAY :]
    h = vector(v)
    modes0 = fit(v, h, DETAILED)
    osc, tide = modes(h, v, future, modes0)
    smooth = v - tide
    tail = smooth[-100:]
    mean = np.nanmean(tail)
    p = osc["full"]
    raw = earlier["mean"][0]
    np.testing.assert_allclose(p + raw, earlier["astro28"], atol=1.0e-9)
    for k, t in osc.items():
        res[k] = mean + t
    med = np.nanmedian(tail)
    group = np.nanmedian(np.nanmean(tail.reshape(4, 25), axis=1))
    res["med"] = med + p
    res["block"] = group + p
    res["cleanquarter"] = base + 0.25 * (mean + p - base)
    # Determine the slope scale entirely from earlier residuals.
    avg = pd.Series(smooth).rolling(100, min_periods=80).mean().to_numpy()
    d = avg[99:] - avg[:-99]
    if np.isfinite(d[-1]):
        rate = d[-1]
        limit = np.nanmax(avg[-672:]) - np.nanmin(avg[-672:])
        reference = np.nanmedian(abs(d)) + np.nanstd(tail)
        f = abs(rate) / max(1.0e-9, reference + abs(rate))
        change = np.clip(rate * (1.0 - np.exp(-future / 24)), -limit, limit)
        res["drift"] = mean + p + change
        res["pulse"] = mean + p + f * change
        res["halve"] = mean + p - 0.5 * (mean - raw) * f
        res["damp"] = mean + p + f * (base - raw - p)
        seen.update(risk=float(f), increment=float(rate))
    # Measurement errors on an earlier week are signed. The two-sided
    # empirical bounds here never use a target observation.
    for week in (1, 2):
        use = week * 7 * DAY
        lag = v[100:] - v[:-100]
        out["repeat" + str(week)] = np.nanquantile(lag[-use:], [0.1, 0.9])
    for label, a, t in [
        ("front", slice(7 * DAY, None), slice(0, 7 * DAY)),
        ("back", slice(None, -7 * DAY), slice(-7 * DAY, None)),
    ]:
        if not fit_ok(v[a]):
            continue
        weight = fit(v[a], h[a], DETAILED)
        est = basis(h[t], DETAILED) @ weight
        constant = np.nanmean(
            (v[a] - basis(h[a], DETAILED) @ weight)[-100:]
            if label == "back"
            else (v[a] - basis(h[a], DETAILED) @ weight)[:100]
        )
        e = v[t] - est - constant
        if np.isfinite(e).sum() > 0.8 * 7 * DAY:
            out[label] = np.nanquantile(e, [0.1, 0.9])
    return res, out, seen


def checks():
    h = np.arange(1, 1345) / 4.0
    t = vector(np.zeros(60 * 96))
    r, _, _ = generate(t * 0 + 19.0, h)
    assert max(np.max(abs(v - 19)) for v in r.values()) < 1.0e-9
    w = lambda s: 100 * np.sin(s * (2 * np.pi / 12.4206012))
    out = {}
    for k, v, f in [
        ("pure", 600 + w(t), 600 + w(h)),
        ("stop", 600 + w(t), h * 0),
        (
            "peak",
            600 + w(t) + np.clip(300 + t * 15, 0, 300),
            600 + w(h) + np.maximum(300 - h * 15, 0),
        ),
    ]:
        r, _, _ = generate(v, h)
        out[k] = {s: np.sqrt(np.mean((z - f) ** 2)) for s, z in r.items()}
    assert out["pure"]["full"] < 2.0
    save("flow-earlier-synthetic.json", out)


def lock(y):
    data = json.loads((HERE / f"flow-earlier-{y}.json").read_text())
    items = {}
    for tag, row in data.items():
        m, site = tag.split("-")
        t = datetime(y, int(m), 1, 8, tzinfo=timezone.utc).timestamp()
        values, meta = read([row])
        for delay in [0, 24]:
            name = tag + "-" + str(delay)
            past = t - delay * 3600 + np.arange(1 - 60 * DAY, 1) * 900
            assert past.max() <= t - delay * 3600
            x = np.array([values.get(int(k), [np.nan])[0] for k in past])
            rec = dict(
                issue=t,
                latest=past.max(),
                meta=meta,
                source=row["sha256"],
                hours=float(np.isfinite(x).sum() / 4),
            )
            items[name] = rec
            h = np.arange(1, 14 * DAY + 1) / 4
            try:
                r, ci, s = generate(x, h + delay)
            except ValueError as exc:
                if str(exc) not in ("history", "inadequate complete windows"):
                    raise
                rec["skip"] = str(exc)
                continue
            # Replay pre-registered primary to double precision.
            np.testing.assert_array_equal(
                assemble(x, h + delay)["quarter"], r["quarter"]
            )
            np.savez_compressed(folder / f"{y}-{name}.npz", **r)
            rec.update(
                checks={k: digest(a) for k, a in r.items()},
                interval={k: v.tolist() for k, v in ci.items()},
                **s,
            )
    save(f"flow-starts-{y}.json", items)


if __name__ == "__main__":
    if sys.argv[1] == "checks":
        checks()
    else:
        {"lock": lock, "grab": grab}[sys.argv[1]](int(sys.argv[2]))
