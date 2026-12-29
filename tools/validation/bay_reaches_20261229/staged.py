"""Freeze scale-sensitive phase estimates. Excluded means no readout from that site."""

from readout import (
    BANDS as BANDS,
    HERE,
    L as L,
    SCR,
    SHORT as SHORT,
    digest,
    driver,
    earlier as earlier,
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
    signed as signed,
    sqlite3,
    stresses,
    timeseries,
    uniform_filter1d,
)
import readout as parent
import bounded_readout as guard
import point_oscillation as pretest
from gauge_predict import harmonics, enabled
from confidence import infer

outbox = SCR / "staged"
outbox.mkdir(exist_ok=True)


def prepare(c, tag, clock, phy, z, back, ref, conn):
    h = (clock - clock[0] + 900) / 3600
    dt = 1 if tag == "late" else 96 if tag == "daygap" else 0
    f = dict(high=1.03, low=0.97).get(tag, 1.0)
    use = (clock[0] - 900) - dt * 900
    pre = driver.Readings(conn)
    sigma = np.zeros(43)
    small = sigma.copy()
    siteinfo = {}
    meter = back.copy()
    coherent = np.zeros(43)
    amplitude = np.zeros(43)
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
        coherent[j] = w["twomin"]
        amplitude[j] = np.nanstd(a[-100:])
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
    lunar = hh / 24.8412
    fade = np.exp(-hh / 336.0)
    slope = np.clip(lunar, 0.0, 1.0)
    later = np.clip(0.5 * lunar, 0.0, 1.0)
    wait = np.clip(lunar - 1.0, 0.0, 1.0)
    retain = -np.expm1(-lunar)
    scale = np.maximum(amplitude, 1.0e-9)
    q = response(back)
    mean = q * small * fade
    arr = dict(
        original=back + mean,
        zero=back,
        one=back + slope * mean,
        two=back + later * mean,
        relax=back + retain * mean,
        matched=back - np.expm1(-4 * lunar) * mean,
        after=back + wait * mean,
        negative=back - later * mean,
        weekly=back + fade * later * mean,
        square=back + sigma**2 * fade * later * q,
        agree=back + small * coherent * fade * later * q,
        cap=back + small * fade * later * scale * np.tanh(q / scale),
    )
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
                        c, tag, clock, phy, z, back, f["meter_harmonic"], conn
                    )
                    name = c + "-" + tag
                    with np.load(pretest.outbox / (name + ".npz")) as earlier:
                        np.testing.assert_allclose(
                            v["original"], earlier["fortnight"], atol=1.0e-7
                        )
                        np.testing.assert_array_equal(v["zero"], earlier["reference"])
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
    save("staged-identity.json", locks)


if __name__ == "__main__":
    freeze()
