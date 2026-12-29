"""Check margins including an entire 25-hour omission. No clock alignment by fit."""

from late_guard import (
    BANDS,
    HERE,
    SHORT,
    digest,
    json,
    labels,
    np,
    old,
    outbox,
    pd,
    pr,
    stresses,
)


def score():
    meta = json.loads((HERE / "guarded-identity.json").read_bytes())
    ids, pair, proof = pr.qual.verify()
    assert len(proof) == 53
    allrows = []
    versus = []
    for c in old:
        h, y, n, base, hold = labels(c)
        for st in stresses:
            name = c + "-" + st
            with np.load(outbox / (name + ".npz")) as f:
                arms = dict(f.items())
            assert {k: digest(a) for k, a in arms.items()} == meta[name]["checks"]
            held = arms.pop("held")
            arr = np.stack(list(arms.values()))
            for k in [st, st + "both"] if st in ("high", "low") else [st]:
                scale = dict(highboth=1.03, lowboth=0.97).get(k, 1.0)
                obs = y * scale
                for band, (lo, hi) in {**BANDS, "five": (0, 120)}.items():
                    ok = np.isfinite(obs) & ((h > lo) & (h <= hi))[:, None]
                    count = ok.sum(axis=0)

                    def rmse(X):
                        return np.sqrt(
                            (np.where(ok, X - obs, 0.0) ** 2).sum(axis=-2)
                            / np.maximum(1, count)
                        )

                    er = rmse(arr)
                    hist = rmse(base)
                    carry = rmse(held)
                    support = count >= 24
                    for m, w in enumerate(arms):
                        r = er[m, support]
                        loss = 100 * (r / hist[support] - 1.0)
                        jj = np.flatnonzero(support)[loss.argmax()]
                        allrows.append(
                            dict(
                                date=c,
                                trial=k,
                                method=w,
                                band=band,
                                n=len(r),
                                reference=hist[support].mean(),
                                value=r.mean(),
                                wins=(loss < 0).sum(),
                                paired=np.isfinite(carry[support]).sum(),
                                hold=(r < carry[support]).sum(),
                                typical=np.median(loss),
                                worse=(loss > 5).sum(),
                                max=loss.max(),
                                site=n[jj],
                            )
                        )
                if c not in pair:
                    continue
                t, z, d, previous, ix = pair[c]
                np.testing.assert_array_equal(z, y[:, ix])
                for band, (lo, hi) in pr.qual.BANDS.items():
                    for j, m in enumerate(ix):
                        if n[m] == pr.EMM:
                            continue
                        site = SHORT[n[m]]
                        good = np.isfinite(z[:, j] + d[:, j]) & (h > lo) & (h <= hi)
                        assert good.sum() >= 24
                        index = np.flatnonzero(good)
                        b = d[good, j]
                        u = arr[:, good, m]

                        def diff(v):
                            e = (u - v) ** 2
                            f = (b - v) ** 2
                            return np.sqrt(f.mean()) - np.sqrt(e.mean(axis=1))

                        obsref = obs[good, m]
                        a = (u - obsref) ** 2
                        f = (b - obsref) ** 2
                        cmp = np.sqrt(f.mean())
                        mse = np.sqrt(a.mean(axis=1))
                        margins = cmp - mse
                        groups = index // 100
                        remove = []
                        for g in np.unique(groups):
                            pick = groups == g
                            left = len(b) - pick.sum()
                            if left < 24:
                                continue
                            remove.append(
                                np.sqrt(
                                    np.maximum(0.0, (f.sum() - f[pick].sum()) / left)
                                )
                                - np.sqrt(
                                    np.maximum(
                                        0.0,
                                        (a.sum(axis=1) - a[:, pick].sum(axis=1)) / left,
                                    )
                                )
                            )
                        changes = [diff(obsref * s) for s in [0.97, 1.03]]
                        for shift in (-1, 1):
                            places = index + shift
                            valid = (places >= 0) & (places < len(h))
                            places = places.clip(0, len(h) - 1)
                            valid &= (
                                np.isfinite(obs[places, m])
                                & (h[places] > lo)
                                & (h[places] <= hi)
                            )
                            v = obs[places[valid], m]
                            if len(v) >= 24:
                                changes.append(
                                    np.sqrt(((b[valid] - v) ** 2).mean())
                                    - np.sqrt(((u[:, valid] - v) ** 2).mean(1))
                                )
                        minimum = np.minimum.reduce(changes)
                        worst = (
                            np.minimum.reduce(remove)
                            if remove
                            else np.full_like(margins, np.nan)
                        )
                        for ii, q in enumerate(arms):
                            versus.append(
                                dict(
                                    date=c,
                                    trial=k,
                                    band=band,
                                    method=q,
                                    n=len(index),
                                    site=site,
                                    strict=site
                                    not in ("Port Chicago", "Prisoners Point"),
                                    value=mse[ii],
                                    other=cmp,
                                    margin=margins[ii],
                                    percent=100 * margins[ii] / cmp,
                                    perturb=minimum[ii],
                                    blocked=worst[ii],
                                )
                            )
    pd.DataFrame(allrows).to_csv(
        HERE / "guarded-scores.csv", index=False, float_format="%.10g"
    )
    dat = pd.DataFrame(versus)
    dat.to_csv(HERE / "guarded-pairs.csv", index=False, float_format="%.10g")
    assert (dat.groupby(["method", "trial", "band"]).size() == 21).all()


if __name__ == "__main__":
    score()
