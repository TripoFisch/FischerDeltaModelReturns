"""Determine if a small RMSE change comes from a single sample."""

from region_review import (
    CASES,
    HERE,
    assembly,
    np,
)
import pandas as pd


def main():
    out = []
    days = []
    methods = "leastref floatmedhalf medflow medflowouter medflowmean fractionflow returnflow".split()
    for c in CASES:
        h, y, held, sites, z = assembly(c, methods)
        for arm in methods:
            for j, name in enumerate(sites):
                m = np.isfinite(y[:, j])
                if m.sum() < 24:
                    continue
                obs = y[m, j]
                base = z["prior"][m, j]
                a = z[arm][m, j]
                b = (base - obs) ** 2
                d = (a - obs) ** 2

                def change(i):
                    return np.sqrt(d[i].mean()) - np.sqrt(b[i].mean())

                all = change(slice(None))
                peak = np.argmax(abs(d - b))
                tags = np.ceil(h[m] / 24).astype(int)
                remain = []
                for k in range(1, 15):
                    sub = tags == k
                    if sub.sum():
                        if (~sub).sum() >= 24:
                            remain.append(change(~sub))
                        days.append(
                            dict(
                                case=c,
                                site=name,
                                arm=arm,
                                day=k,
                                n=sub.sum(),
                                change=change(sub),
                                omitted=change(~sub) if (~sub).sum() >= 24 else np.nan,
                                largest_gap=np.diff(
                                    np.r_[24 * (k - 1), h[m][sub], 24 * k + 0.25]
                                ).max()
                                - 0.25,
                            )
                        )

                def error(scale):
                    return np.sqrt(np.mean((a - scale * obs) ** 2)) - np.sqrt(
                        np.mean((base - scale * obs) ** 2)
                    )

                if not remain:
                    continue
                out.append(
                    dict(
                        case=c,
                        site=name,
                        arm=arm,
                        count=len(a),
                        raw=all,
                        except_one=change(np.arange(len(a)) != peak),
                        max_day=max(remain),
                        min_day=min(remain),
                        high=error(1.03),
                        low=error(0.97),
                        typical=np.median(abs(a - base)),
                        above=(abs(a - base) > 0.03 * abs(obs)).mean(),
                        before=np.sqrt(b.mean()),
                        after=np.sqrt(d.mean()),
                    )
                )
    pd.DataFrame(out).to_csv(HERE / "removal.csv", index=False)
    pd.DataFrame(days).to_csv(HERE / "removal-days.csv", index=False)


if __name__ == "__main__":
    main()
