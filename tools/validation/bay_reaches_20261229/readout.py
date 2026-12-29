"""Separate hydraulic, hybrid point and gauge-led forecasts on common samples."""

from packet import (
    BANDS as BANDS,
    HERE as HERE,
    L as L,
    SCR,
    digest,
    earlier,
    json as json,
    labels as labels,
    last_wave,
    np,
    out,
    pd as pd,
    prior_inputs,
    route as route,
    save,
    signed,
    uniform_filter1d,
)
from protect import raw
from meter_ec import get_sites, timeseries, package, driver, sqlite3
from gauge_predict import enabled, project
from margin_tables import SHORT as SHORT

proxy = SCR / "hybridread"
proxy.mkdir(exist_ok=True)
old = ["aug19", "sep03", "oct03", "oct18", "nov02", "nov19"]
stresses = ["ideal", "high", "low", "daygap", "late", "spike"]


def physical(c, k):
    t, y, n, clock, v = prior_inputs(c, k)
    u = clock[0] - 900
    archive = {}
    with np.load(SCR / (c + "-motion.npz")) as a:
        dist = a["travel"]
    assert y.shape[1] == 43
    for tag in stresses:
        stress = "ideal" if tag == "spike" else tag
        z = v.copy()
        tide = z.copy()
        lead = (clock - u) / 3600.0
        scale = np.full(43, np.nan)
        active = np.zeros(43, bool)
        for j in range(43):
            earlier_set = earlier(t, y[:, j], u, stress)
            if earlier_set is None:
                continue
            h, p = earlier_set
            if tag == "spike":
                p[-1] *= 1.30
            active[j] = True
            if h[-1] - h[-6] <= 2.25 and (
                tag == "spike"
                or "localday" in raw(t, y[:, j], clock, v[:, j], None, stress)
            ):
                z[:, j] = np.maximum(
                    0.0,
                    v[:, j]
                    + (last_wave(h, p) - v[0, j])
                    * np.exp(-dist[:, j])
                    * np.exp(-lead / 6.2103),
                )
            centre = uniform_filter1d(v[:, j], 99, mode="reflect")[0]
            recent = p[h > -25]
            a = recent.mean() - centre
            b = p.mean() - centre
            q = signed(a, b)
            sigma = np.hypot(max(recent.std(), p.std()), 0.03 * max(1.0, recent.mean()))
            scale[j] = sigma
            trend = np.clip(q, -sigma, sigma) * (q * (a - b) > 0)
            tide[:, j] = np.maximum(
                0.0,
                z[:, j] - np.expm1(-lead / 6.2103) * trend * np.exp(-lead / 12.4206),
            )
        if k == "medtwothirds":
            with np.load(out / f"{tag}-{c}.npz") as test:
                np.testing.assert_allclose(test["earlier"], z, rtol=1e-11, atol=1.0e-7)
                np.testing.assert_allclose(test["tides"], tide, rtol=1e-11, atol=1.0e-7)
        blind = tide.copy()
        blind[:, 2:10] = v[:, 2:10]
        archive[tag] = (v, z, tide, blind, scale)
    return archive


def forecasts(c):
    _, _, names, stamp, base = prior_inputs(c, "prior")
    prior = {}
    issues = []
    conn = sqlite3.connect(
        (package(c) / "gauges.sqlite").as_uri() + "?mode=ro&immutable=1", uri=True
    )
    try:
        pre = driver.Readings(conn)
        for j, r in enumerate(get_sites(c)):
            a = timeseries(pre, r["site"], int(stamp[0]) - 900)[-96 * 29 :]
            q = a[-96 * 7 :]
            if not enabled(q) or not np.isfinite(q[-12:]).any():
                continue
            h = (stamp - stamp[0] + 900) / 3600
            p, w = project(a, h)
            last = float(r["hold"])
            assert np.allclose(p["hold"], last)
            for k, arr in p.items():
                prior.setdefault(k, np.full_like(base, np.nan))[:, j] = arr
            issues.append(
                dict(
                    index=j,
                    name=names[j],
                    site=r["site"],
                    used28=enabled(a[-96 * 28 :]),
                    weight=w,
                    history=digest(a),
                    n=int(np.isfinite(a).sum()),
                )
            )
    finally:
        conn.close()
    assert prior
    return prior, issues


def lock_readout():
    meta = {}
    for c in old:
        pre, issues = forecasts(c)
        values = {"meter_" + k: a for k, a in pre.items()}
        for kind, prefix in [
            ("medtwothirds", "sudden"),
            ("restartbaserecent", "explicit"),
            ("restartstrongrecent", "steady"),
            ("restartlocalrecent", "analytic"),
        ]:
            for tag, (v, z, tide, blind, scale) in physical(c, kind).items():
                vals = {"tide": tide, "blind": blind}
                if tag == "ideal":
                    vals.update(physical=v, impulse=z)
                for m, a in vals.items():
                    values[prefix + "_" + tag + "_" + m] = a
                if prefix != "steady" or tag != "ideal":
                    continue
                meter = pre["harmonic"]
                hold = pre["hold"]
                present = np.isfinite(meter) & np.isfinite(scale)
                d = np.abs(meter - tide) / scale
                agree = 1 / (1 + d * d)
                for k, x in dict(
                    equal=0.5 * meter + 0.5 * tide,
                    heavy=0.75 * meter + 0.25 * tide,
                    shrink=tide + (meter - tide) * agree,
                    contrary=meter + (tide - meter) * agree,
                    decide=np.where(d < 1.0, meter, tide),
                    triple=(hold + meter + tide) / 3,
                    trim=np.median(np.stack([meter, hold, tide]), 0),
                ).items():
                    values["mixed_" + k] = np.where(present, x, tide)
        for k, a in values.items():
            if not k.startswith("meter"):
                assert np.isfinite(a).all() and a.min() >= 0
        meta[c] = dict(issues=issues, hash={k: digest(a) for k, a in values.items()})
        np.savez_compressed(proxy / (c + ".npz"), **values)
    save("common-readout.json", meta)


if __name__ == "__main__":
    lock_readout()
