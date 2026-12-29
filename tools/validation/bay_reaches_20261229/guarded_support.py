"""Return to the pre-existing seven-day persistence eligibility without a new forecast."""

from late_guard import (
    BANDS,
    HERE,
    digest,
    json,
    labels,
    np,
    old,
    outbox,
    pd,
)


def report():
    z = []
    validity = []
    lock = json.loads((HERE / "guarded-identity.json").read_bytes())
    for c in old:
        h, y, n, base, hold = labels(c)
        with np.load(outbox / (c + "-ideal.npz")) as f:
            arrays = dict(f.items())
        assert {k: digest(x) for k, x in arrays.items()} == lock[c + "-ideal"]["checks"]
        longer = arrays.pop("held")
        common = np.isfinite(longer + hold)
        np.testing.assert_allclose(longer[common], hold[common], atol=1.0e-9)
        for j in np.flatnonzero(np.isfinite(longer) != np.isfinite(hold)):
            validity.append(
                dict(date=c, station=n[j], extended=longer[j], previous=hold[j])
            )
        for band, (l, u) in {**BANDS, "five": (0, 120)}.items():
            ok = np.isfinite(y) & ((h > l) & (h <= u))[:, None]
            count = ok.sum(0)
            er = lambda x: np.sqrt(
                (np.where(ok, x - y, 0.0) ** 2).sum(0) / np.maximum(count, 1)
            )
            ref = er(hold)
            prior = er(base)
            for k, a in arrays.items():
                v = er(a)
                for j in np.flatnonzero(count >= 24):
                    z.append(
                        dict(
                            date=c,
                            station=n[j],
                            excluded=2 <= j < 10,
                            band=band,
                            name=k,
                            n=count[j],
                            rmse=v[j],
                            release=prior[j],
                            held=ref[j],
                        )
                    )
    d = pd.DataFrame(z)
    d.to_csv(HERE / "guarded-same.csv", index=False, float_format="%.10g")
    pd.DataFrame(validity).to_csv(HERE / "guarded-availability.csv", index=False)
    print(validity)
    for k in ["ramp", "rampblind", "guard", "hydraulic"]:
        q = d[d.name == k]
        for key, b in q[q.band.isin(["whole", "d14"])].groupby("band"):
            print(
                k,
                key,
                b.rmse.mean(),
                (b.rmse < b.held).sum(),
                b.held.count(),
                b.held.mean(),
                (b.release < b.held).sum(),
            )


if __name__ == "__main__":
    report()
