"""Clock-stable, measurement-only readouts with no gate selected by site."""

import staged as past
from staged import (
    BANDS as BANDS,
    HERE,
    L,
    SCR,
    SHORT as SHORT,
    digest,
    driver,
    earlier as earlier,
    enabled,
    get_sites,
    harmonics,
    infer,
    json,
    labels as labels,
    np,
    old,
    package,
    pd as pd,
    pr as pr,
    prior_inputs,
    save,
    signed,
    sqlite3,
    stresses,
    timeseries,
    uniform_filter1d,
)

outbox = SCR / "guarded"
outbox.mkdir(exist_ok=True)


def variants(c, st, v, reader, when):
    h = (np.arange(len(v["zero"])) + 1) / 4
    a = v["zero"]
    older = np.zeros_like(a)
    fixed = older.copy()
    delay = 1 if st == "late" else 96 if st == "daygap" else 0
    gain = {"high": 1.03, "low": 0.97}.get(st, 1.0)
    # Always use an earlier archive, including in the perturbation experiments.
    senior = get_sites(c if c != "sep18" else "aug19")
    for j, station in enumerate(senior):
        y = (
            timeseries(reader, station["site"], int(when) - (delay + 1) * 900)[-2784:]
            * gain
        )
        if not enabled(y[-672:]) or not np.isfinite(y[-12:]).any():
            continue
        q = y[-2016:]
        if not enabled(q):
            q = y[-672:]
        for extra, d in [(0, older), (1, fixed)]:
            lead = h + (extra + delay) / 4
            z = np.maximum(0.0, harmonics(q, lead)[1]) - a[:, j]
            amp = infer(y, lead)["four"]
            d[:, j] = (
                0.5
                * (z - uniform_filter1d(z, 99, mode="reflect"))
                * amp
                * np.exp(-h / 336.0)
            )
    lunar = h[:, None] / L
    basic = v["original"] - a
    # Only the sign and common extent of the proposed departure are used.
    moved = signed(basic, older)
    aligned = signed(basic, fixed)
    strict = signed(moved, aligned)
    gate = np.clip(lunar - 2, 0.0, 1.0)
    signals = dict(
        unshifted=basic,
        early=moved,
        time=aligned,
        same=strict,
        confidence=strict * np.clip(0.5 * lunar, 0.0, 1.0),
        opposite=-strict,
        immediate=basic * (lunar >= 2),
        ramp=gate * basic,
        cosine=(0.5 - 0.5 * np.cos(np.pi * gate)) * basic,
        guard=gate * strict,
    )
    z = {"hydraulic": v["hydraulic"], "zero": a}
    for k, change in signals.items():
        z[k] = np.maximum(0.0, a + change)
        b = z[k + "blind"] = z[k].copy()
        b[:, 2:10] = v["hydraulic"][:, 2:10]
    return dict(z, held=v["held"])


def freeze_end():
    start = json.loads((HERE / "staged-identity.json").read_bytes())
    close = {}
    for c in old:
        t0 = int(prior_inputs(c, "prior")[3][0]) - 900
        conn = sqlite3.connect(
            (package(c) / "gauges.sqlite").as_uri() + "?mode=ro&immutable=1", uri=True
        )
        try:
            for st in stresses:
                name = c + "-" + st
                with np.load(past.outbox / (name + ".npz")) as f:
                    v = dict(f.items())
                assert {k: digest(a) for k, a in v.items()} == start[name]["checks"]
                z = variants(c, st, v, driver.Readings(conn), t0)
                np.testing.assert_allclose(z["unshifted"], v["original"], atol=1.0e-7)
                close[name] = dict(checks={k: digest(a) for k, a in z.items()})
                np.savez_compressed(outbox / (name + ".npz"), **z)
        finally:
            conn.close()
    save("guarded-identity.json", close)


if __name__ == "__main__":
    freeze_end()
