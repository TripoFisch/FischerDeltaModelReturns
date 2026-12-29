"""Disjoint September transfer using the pre-existing forecast-only clock."""

from late_guard import (
    BANDS,
    HERE,
    digest,
    driver,
    earlier,
    enabled,
    get_sites,
    harmonics,
    json,
    labels,
    np,
    outbox,
    package,
    past,
    pd,
    prior_inputs,
    save,
    sqlite3,
    timeseries,
    variants,
)
import packet as previous


def issue():
    c = "sep18"
    t, y, names, clock, phys = prior_inputs(c, "medtwothirds")
    assert names == prior_inputs("aug19", "prior")[2]
    conn = sqlite3.connect(
        (package(c) / "gauges.sqlite").as_uri() + "?mode=ro&immutable=1", uri=True
    )
    reader = driver.Readings(conn)
    t0 = int(clock[0]) - 900
    copy = np.stack(
        [timeseries(reader, r["site"], t0) for r in get_sites("aug19")], axis=1
    )
    np.testing.assert_array_equal(y[::3], copy[-673:])
    with np.load(previous.out / "ideal-sep18.npz") as v:
        z = v["tides"]
        m = v["earlier"]
        meta = json.loads((HERE / "packet-ideal.json").read_bytes())[c]["checks"]
        assert digest(z) == meta["tides"] and digest(m) == meta["earlier"]
    flag = np.zeros(43, bool)
    ref = np.full_like(phys, np.nan)
    for j in range(43):
        a = earlier(t, y[:, j], t0, "ideal")
        if a is not None:
            h, v = a
            last = v[h > -25].mean()
            flag[j] = abs(v.mean() - last) > 0.03 * max(1.0, last)
        x = copy[-2016:, j]
        if not enabled(x):
            x = x[-672:]
        if enabled(x):
            ref[:, j] = np.maximum(0.0, harmonics(x, (clock - t0) / 3600)[1])
    b = np.where(flag, z, m)
    v, rows, held = past.prepare("aug19", "ideal", clock, phys, z, b, ref, conn)
    v.update(held=held, hydraulic=phys)
    result = variants(c, "ideal", v, reader, t0)
    conn.close()
    save(
        "guarded-september.json",
        dict(
            water=digest(phys),
            sites=rows,
            initial=digest(copy),
            methods={k: digest(x) for k, x in result.items()},
        ),
    )
    np.savez_compressed(outbox / "other.npz", **result)


def score():
    with np.load(outbox / "other.npz") as f:
        z = dict(f.items())
    assert {k: digest(x) for k, x in z.items()} == json.loads(
        (HERE / "guarded-september.json").read_bytes()
    )["methods"]
    h, y, n, base, hold = labels("sep18")
    np.testing.assert_allclose(hold, z.pop("held"), equal_nan=True)
    r = []
    for k, a in z.items():
        for band, (l, u) in {**BANDS, "five": (0.0, 120.0)}.items():
            ok = np.isfinite(y) & ((h > l) & (h <= u))[:, None]
            count = ok.sum(0)
            er = lambda x: np.sqrt(
                (np.where(ok, x - y, 0.0) ** 2).sum(0) / np.maximum(count, 1)
            )
            e, p, q = er(a), er(base), er(hold)
            for j in np.flatnonzero(count >= 24):
                r.append(
                    dict(
                        band=band,
                        n=count[j],
                        site=n[j],
                        method=k,
                        value=e[j],
                        base=p[j],
                        hold=q[j],
                    )
                )
    pd.DataFrame(r).to_csv(HERE / "guarded-september.csv", index=False)


if __name__ == "__main__":
    issue()
    score()
