"""Freeze scale-sensitive phase estimates. Excluded means no readout from that site."""

from readout import (
    BANDS as BANDS,
    HERE,
    SCR,
    SHORT as SHORT,
    digest,
    driver,
    get_sites,
    json,
    labels as labels,
    np,
    old,
    package,
    pd as pd,
    pr as pr,
    prior_inputs,
    save,
    sqlite3,
    stresses,
    timeseries,
    uniform_filter1d,
)
import readout as parent
import bounded_readout as guard
from gauge_predict import harmonics, BASIC, enabled, basis
from confidence import infer

outbox = SCR / "osc"
outbox.mkdir(exist_ok=True)


def ellipse(a, b, h):
    X = basis(h, BASIC)
    ctr = X - X.mean(0)
    f = np.linalg.lstsq(ctr, np.c_[a, b], rcond=None)[0]
    z = f[:4] + 1j * f[4:]
    s, t = np.split(z, 2, axis=1)
    A = abs(s)
    B = abs(t)
    rot = t / np.maximum(1.0e-8, B) * A

    def val(d):
        return ctr @ np.r_[d.real, d.imag]

    return dict(
        phase=val(rot - s),
        amplitude=val(s / np.maximum(1.0e-8, A) * (B - A)),
        vector=val(t - s),
        residual=(b - a) - val(t - s),
        opposite=val(np.conj(t * s.conjugate() / np.maximum(1.0e-8, B * A)) * s - s),
    )


def prepare(c, tag, clock, phy, z, back, ref, conn, impulse):
    h = (clock - clock[0] + 900) / 3600
    dt = 1 if tag == "late" else 96 if tag == "daygap" else 0
    f = dict(high=1.03, low=0.97).get(tag, 1.0)
    use = (clock[0] - 900) - dt * 900
    pre = driver.Readings(conn)
    sigma = np.zeros(43)
    small = sigma.copy()
    siteinfo = {}
    meter = back.copy()
    held = np.full(43, np.nan)
    for j, r in enumerate(get_sites(c)):
        a = timeseries(pre, r["site"], int(use))[-96 * 29 :] * f
        finite = np.flatnonzero(np.isfinite(a))
        if not len(finite):
            continue
        if tag == "spike":
            a[finite[-1]] *= 1.30
        held[j] = a[finite[-1]]
        if not enabled(a[-672:]) or not np.isfinite(a[-12:]).any():
            continue
        q = a[-2016:]
        if not enabled(q):
            q = a[-672:]
        w = infer(a, h + dt / 4.0)
        sigma[j] = w["normal"]
        small[j] = w["four"]
        v = harmonics(q, h + dt / 4.0)[1]
        meter[:, j] = np.maximum(0.0, v)
        if tag == "ideal":
            np.testing.assert_allclose(meter[:, j], ref[:, j], atol=1.0e-7)
        siteinfo[r["site"]] = dict(
            weight=w["normal"], guard=w["four"], receipt=digest(a), index=j
        )
    F = lambda x: uniform_filter1d(x, 99, axis=0, mode="reflect")
    response = lambda x: 0.5 * ((meter - x) - F(meter - x))
    hh = h[:, None]
    arr = dict(
        full=back + sigma * response(back),
        conservative=back + small * response(back),
        plain=z,
        reference=back,
        day=back + small * response(back) * np.exp(-hh / 24.8412),
        week=back + small * response(back) * np.exp(-hh / 168),
        fortnight=back + small * response(back) * np.exp(-hh / 336),
        gaussian=back + small * response(back) * np.exp(-((hh / 168) ** 2)),
    )
    # Preserve a legacy comparator that reads at all gauges.
    correction = ref if tag == "ideal" else meter
    both = np.where(np.isfinite(correction), correction, z)
    arr["original"] = z + sigma * 0.5 * ((both - z) - F(both - z))
    arr["pulse"] = impulse
    for k, v in ellipse(back, meter, h).items():
        arr[k] = back + 0.5 * small * v
    arrays = {}
    for k, a in arr.items():
        a = np.maximum(a, 0.0)
        no = a.copy()
        no[:, 2:10] = phy[:, 2:10]
        np.testing.assert_array_equal(no[:, 2:10], phy[:, 2:10])
        arrays[k] = a
        arrays[k + "blind"] = no
    return arrays, siteinfo, held


def freeze():
    locks = {}
    meta = json.loads((HERE / "common-readout.json").read_bytes())
    alt = json.loads((HERE / "second-readout.json").read_bytes())
    for c in old:
        clock = prior_inputs(c, "prior")[3]
        with (
            np.load(parent.proxy / (c + ".npz")) as f,
            np.load(guard.proxy / (c + ".npz")) as g,
        ):
            assert all(digest(f[k]) == v for k, v in meta[c]["hash"].items())
            assert all(digest(g[k]) == v for k, v in alt[c]["hash"].items())
            conn = sqlite3.connect(
                (package(c) / "gauges.sqlite").as_uri() + "?mode=ro&immutable=1",
                uri=True,
            )
            try:
                for tag in stresses:
                    # No gauge readout at any of the held locations for blind arms.
                    phy = f["steady_ideal_physical"]
                    z = f["steady_" + tag + "_tide"]
                    back = g["input_" + tag + "_active"]
                    v, details, held = prepare(
                        c,
                        tag,
                        clock,
                        phy,
                        z,
                        back,
                        f["meter_harmonic"],
                        conn,
                        g["input_" + tag + "_off"],
                    )
                    name = c + "-" + tag
                    v["hydraulic"] = phy
                    assert all(
                        np.isfinite(x).all() and x.min() >= 0 for x in v.values()
                    )
                    v["held"] = held
                    locks[name] = dict(
                        sites=details, checks={k: digest(x) for k, x in v.items()}
                    )
                    np.savez_compressed(outbox / (name + ".npz"), **v)
            finally:
                conn.close()
    save("osc-identity.json", locks)


if __name__ == "__main__":
    freeze()
