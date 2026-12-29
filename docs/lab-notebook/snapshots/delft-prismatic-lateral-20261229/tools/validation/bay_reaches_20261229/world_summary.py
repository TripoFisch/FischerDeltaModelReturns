"""Paired comparisons, one row per field forcing and a separate equal-estuary view."""

from rigter import HERE, pd, np
from pathlib import Path
import sys


def load():
    files = sorted(HERE.glob("world-[25]00-*-*-*.csv")) + sorted(
        HERE.glob("world-250-*-*-*.csv")
    )
    assert len(files) == 24, len(files)
    return pd.concat([pd.read_csv(f) for f in files], ignore_index=True)


def summarize(a, out):
    assert not a.duplicated(["case", "grid", "extension", "arm"]).any()
    summary = []
    per = []
    for (dx, ext), z in a.groupby(["grid", "extension"]):
        assert len(z) == 96
        v = z.pivot(index="case", columns="arm", values="error")
        settled = z.pivot(index="case", columns="arm", values="stable")
        bounded = z.pivot(index="case", columns="arm", values="edge").eq(False)
        loc = z[z.arm == 6].set_index("case")
        ok = v.notna().all(axis=1)
        accepted = (
            ok & settled.all(axis=1) & bounded.all(axis=1) & (loc.expected < loc.L)
        )
        for group, support in [
            ("present", ok),
            ("bounded", ok & bounded.all(axis=1) & (loc.expected < loc.L)),
            ("accepted", accepted),
        ]:
            f = v.loc[support].abs() / 1000
            site = loc.loc[support, "site"]
            for k in (0, 4, 6):
                scores = f[k].groupby(site).mean()
                summary.append(
                    dict(
                        grid=dx,
                        extension=ext,
                        mask=group,
                        arm=k,
                        n=len(f),
                        sites=len(scores),
                        settled=int(settled[k][support].sum()),
                        mae=f[k].mean(),
                        median=f[k].median(),
                        bias=v[k][support].mean() / 1000,
                        equal=scores.mean(),
                        beat0=int((f[k] < f[0]).sum()),
                        beat4=int((f[k] < f[4]).sum()),
                        site4=int((scores < f[4].groupby(site).mean()).sum()),
                    )
                )
                for index, item in scores.items():
                    per.append(
                        dict(
                            grid=dx,
                            extension=ext,
                            mask=group,
                            arm=k,
                            site=index,
                            n=(site == index).sum(),
                            mae=item,
                        )
                    )
    for name, rows in (("summary", summary), ("site", per)):
        table = pd.DataFrame(rows)
        table.to_csv(HERE / f"{out}-{name}.csv", index=False)
        if name == "summary":
            print(
                table.query("grid==250 and mask!='bounded'")
                .round(2)
                .to_string(index=False)
            )


if __name__ == "__main__":
    a = load()
    summarize(a, "world")
    b = a.query("grid==250 and extension==0 and arm==6")
    print(
        b.groupby(["site", "fail"], dropna=False)
        .agg(
            {
                "stable": "sum",
                "case": "count",
                "predicted": "mean",
                "expected": "mean",
                "delta": "max",
                "drift_state": "max",
            }
        )
        .round(3)
    )
    print("physical failures", a.fail.value_counts())
