"""Simultaneous masks for EC station and competitor estimates."""

from bounded_readout import (
    BANDS,
    HERE,
    SHORT,
    digest,
    json,
    labels,
    np,
    old,
    pd,
    pr,
    proxy,
)


def score():
    ids, matching, proof = pr.qual.verify()
    assert len(proof) == 53
    main = json.loads((HERE / "second-readout.json").read_bytes())
    oldmeta = json.loads((HERE / "common-readout.json").read_bytes())
    rows = []
    pairs = []
    for c in old:
        h, y, names, base, hold = labels(c)
        with np.load(proxy / (c + ".npz")) as f:
            arrays = dict(f.items())
        assert {k: digest(a) for k, a in arrays.items()} == main[c]["hash"]
        for j, n in enumerate(names):
            valid = np.isfinite(y[:, j])
            release = base[:, j]
            uniform = arrays["steady_ideal_tide"][:, j]
            blk = {k: q[:, j] for k, q in arrays.items() if np.isfinite(q[:, j]).all()}
            A = np.column_stack(tuple(blk.values()))
            for band, (lo, hi) in {**BANDS, "five": (0.0, 120.0)}.items():
                keep = valid & (h > lo) & (h <= hi)
                if keep.sum() < 24:
                    continue
                obs = y[keep, j]
                er = A[keep] - obs[:, None]
                gaps = er.mean(0)
                rms = np.sqrt((er**2).mean(0))
                score = lambda a: np.sqrt(np.mean((a - obs) ** 2))
                common = dict(
                    date=c,
                    site=n,
                    excluded=2 <= j < 10,
                    supported=any(r["index"] == j for r in oldmeta[c]["issues"]),
                    band=band,
                    n=keep.sum(),
                    hold=score(hold[j]),
                    base=score(release[keep]),
                    ref=score(uniform[keep]),
                )
                for p, k in enumerate(blk):
                    rows.append(dict(**common, method=k, value=rms[p], bias=gaps[p]))
        if c not in matching:
            continue
        t, obs, other, oldest, ix = matching[c]
        np.testing.assert_array_equal(obs, y[:, ix])
        for i, j in enumerate(ix):
            if names[j] == pr.EMM:
                continue
            name = SHORT[names[j]]
            for band, (lo, hi) in pr.qual.BANDS.items():
                g = (h > lo) & (h <= hi) & np.isfinite(obs[:, i] + other[:, i])
                assert g.sum() >= 24
                actual = obs[g, i]
                ref = other[g, i]
                common = dict(
                    date=c,
                    site=name,
                    strict=name not in ("Prisoners Point", "Port Chicago"),
                    band=band,
                    n=g.sum(),
                    other=pr.metrics(ref, actual)["rmse"],
                    hold=pr.metrics(oldest[i], actual)["rmse"],
                )
                for k, x in dict(arrays, release=base).items():
                    if not np.isfinite(x[g, j]).all():
                        continue
                    u = pr.compare(x[g, j], ref, actual)
                    pairs.append(
                        dict(
                            **common,
                            method=k,
                            value=u["rmse"],
                            margin=u["gain"],
                            stable=u["stable"],
                        )
                    )
    df = pd.DataFrame(rows)
    for key, r in df.groupby(df.method.str.split("_").str[0]):
        r.to_csv(HERE / f"follow-{key}.csv", index=False, float_format="%.10g")
    pd.DataFrame(pairs).to_csv(
        HERE / "follow-qual.csv", index=False, float_format="%.10g"
    )
    summary = []
    for (k, band), z in df.groupby(["method", "band"]):
        for scope, b in [
            ("all", z),
            ("support", z[z.supported]),
            ("excluded", z[z.excluded]),
        ]:
            if not len(b):
                continue
            b = b[b.base > 0]
            shift = 100 * (b.value / b.base - 1)
            summary.append(
                dict(
                    method=k,
                    band=band,
                    scope=scope,
                    n=len(b),
                    value=b.value.mean(),
                    release=b.base.mean(),
                    wins=(shift < 0).sum(),
                    hold=(b.value < b.hold - 1.0e-8).sum(),
                    paired=b.hold.notna().sum(),
                    typical=shift.median(),
                    veto=(shift > 5).sum(),
                    worst=shift.max(),
                    reference=b.ref.mean(),
                )
            )
    pd.DataFrame(summary).to_csv(
        HERE / "follow-combined.csv", index=False, float_format="%.10g"
    )


if __name__ == "__main__":
    score()
