"""Matched support for short-memory versus field-only conductivity."""

from renewal import (
    BANDS,
    CASES,
    HERE,
    OUT,
    TESTS,
    arms,
    assembly,
    digest,
    json,
    np,
    patch,
    pd,
    qual,
    reg,
    save,
    september,
    state,
)


def run():
    lock = json.loads((HERE / "renewal-lock.json").read_bytes())
    records = []
    leads = []
    for c in [*CASES, "sep18"]:
        if c == "sep18":
            t, z, names, clock, base = state()
            with np.load(september.D / "targets.npz") as f:
                index = json.loads(
                    (HERE / "september-cloudzero-forecast.json").read_bytes()
                )["index"]
                pos = np.searchsorted(f["t"], clock)
                np.testing.assert_array_equal(f["t"][pos], clock)
                y = f["truth"][pos][:, index]
            h = (clock - september.origin) / 3600.0
            recent = z[t >= september.origin - 21600]

            def final(v):
                val = v[np.isfinite(v)]
                return val[-1] if len(val) else np.nan

            hold = np.array([final(v) for v in recent.T])
            keys = ["ideal", "weekly", "original"]
        else:
            h, y, hold, names, p = assembly(c, [])
            base = p["prior"]
            keys = TESTS
        for key in keys:
            for arm in arms:
                tag = c + "-" + key + arm
                with np.load(OUT / (tag + ".npz")) as f:
                    a = f["y"]
                assert digest(a) == lock[tag]["hash"]
                if arm == "unchanged":
                    ref = a
                ok = np.isfinite(y)
                applied = [n in lock[tag]["sites"] for n in names]
                for band, (l, r) in BANDS.items():
                    m = (h > l) & (h <= r)
                    count = ok[m].sum(0)

                    def rm(x):
                        return np.sqrt(
                            np.nansum(((x - y)[m]) ** 2, axis=0) / np.maximum(1, count)
                        )

                    vals = [rm(x) for x in (base, ref, a, hold)]
                    for j in np.flatnonzero(count >= 24):
                        orig, v0, v1, v2 = [b[j] for b in vals]
                        records.append(
                            dict(
                                case=c,
                                method=arm,
                                stress=key,
                                band=band,
                                site=names[j],
                                n=count[j],
                                changed=applied[j],
                                before=orig,
                                reference=v0,
                                estimate=v1,
                                hold=v2 if np.isfinite(hold[j]) else np.nan,
                                excluded=2 <= j < 10,
                            )
                        )
                if key != "ideal":
                    continue
                bins = np.where(h <= 24, h * 4, 96 + np.ceil(h / 24.0) - 1).astype(int)
                for col in np.unique(bins):
                    m = bins == col
                    n = ok[m].sum(0)

                    def rm(x):
                        return np.sqrt(
                            np.nansum(((x - y)[m]) ** 2, axis=0) / np.maximum(1, n)
                        )

                    r, s, f = rm(ref), rm(a), rm(hold)
                    valid = n >= min(24, m.sum())
                    diff = s[valid] - r[valid]
                    pair = valid & np.isfinite(hold)
                    leads.append(
                        dict(
                            case=c,
                            arm=arm,
                            step=col,
                            n=valid.sum(),
                            before=r[valid].mean(),
                            after=s[valid].mean(),
                            sum=diff.sum(),
                            smallest=diff.min(),
                            wins=(diff < 0).sum(),
                            paired=pair.sum(),
                            better=(s[pair] < f[pair]).sum(),
                            original=(r[pair] < f[pair]).sum(),
                        )
                    )
    df = pd.DataFrame(records)
    for k, r in df.groupby("case"):
        r.to_csv(HERE / (k + "-renewal-comparison.csv"), index=False)
    pd.DataFrame(leads).to_csv(HERE / "renewal-lead.csv", index=False)
    cut = []
    for (key, k, band), q in df[(df.case != "sep18")].groupby(
        ["stress", "method", "band"]
    ):
        for loc in ["site", "case"]:
            sums = q.groupby(loc)[["estimate", "reference", "before"]].sum()
            n = q.groupby(loc).size()
            for baseline in ["reference", "before"]:
                delta = (
                    (q.estimate - q[baseline]).sum() - (sums.estimate - sums[baseline])
                ) / (len(q) - n)
                cut.append(
                    dict(
                        arm=k,
                        stress=key,
                        band=band,
                        dropped=loc,
                        control=baseline,
                        maximum=delta.max(),
                        minimum=delta.min(),
                        worst=delta.idxmax(),
                    )
                )
    pd.DataFrame(cut).to_csv(HERE / "renewal-removal.csv", index=False)
    with patch.object(reg, "SCR", OUT):
        matches, totals = qual(["ideal" + a for a in arms])
    save("renewal-qual.json", matches)
    save("renewal-skill.json", totals)


if __name__ == "__main__":
    run()
