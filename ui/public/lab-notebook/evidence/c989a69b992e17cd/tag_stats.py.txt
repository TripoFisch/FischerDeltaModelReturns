"""Contrast the flushing time of the channel inventory with the peak removal time."""

import pandas as pd
from pathlib import Path

root = Path(__file__).resolve().parent
scores = []
pairs = []


def label(file):
    return file.name[7:-11]


for path in sorted(root.glob("return-*-scores.csv")):
    code = label(path)
    scope, dx, depth, arm, sub, vol, layer = code.split("-")
    raw = pd.read_csv(path)
    t = pd.read_csv(root / f"return-{code}-age.csv")
    a = raw.query("stable").set_index("case")
    age = t[t.case.isin(a.index)].pivot(index="case", columns="tide", values="remain")
    if not len(a):
        continue
    scores.append(
        dict(
            code=code,
            n=len(a),
            fails=len(raw) - len(a),
            max_mae=a.dmax.abs().mean(),
            min_mae=a.dmin.abs().mean(),
            swing_mae=a.dswing.abs().mean(),
            mode=a.day_mode.median(),
            restricted=a.censored_days.median(),
            longest=a.censored_days.max(),
            first=age[1].median(),
            fifth=age[5].median(),
            tenth=age[10].median(),
            sixteen=age[16].median(),
            last=age[48].max(),
            bottom_in=a.lower_in.median(),
            bottom_out=a.lower_out.median(),
            returned=a.gross_import.median(),
            largest_residual=a[
                [
                    "tag_error",
                    "old_balance",
                    "outside_tag_balance",
                    "sea_balance",
                    "water_error",
                    "residual",
                ]
            ]
            .max()
            .max(),
        )
    )
    refcode = "ALL-500-8-6-1-0-0"
    ref = (
        pd.read_csv(root / f"return-{refcode}-scores.csv")
        .query("stable")
        .set_index("case")
    )

    def contrast(ref, kind):
        match = a.index.intersection(ref.index)
        left, right = a.loc[match], ref.loc[match]

        def delta(k):
            return (left[k] - right[k]).abs()

        pairs.append(
            dict(
                code=code,
                control=kind,
                n=len(match),
                better=(left.dmax.abs() < right.dmax.abs()).sum(),
                change=(left.dmax.abs() - right.dmax.abs()).mean(),
                mean_time=delta("censored_days").mean(),
                worst_time=delta("censored_days").max(),
                max_shift=delta("dmax").mean(),
                worst_shift=delta("dmax").max(),
                bottom=delta("lower_in").mean(),
            )
        )

    contrast(ref, "fixed")
    if sub == "2":
        contrast(
            pd.read_csv(root / f"return-check-{dx}-8-{arm}-1-{vol}-{layer}-scores.csv")
            .query("stable")
            .set_index("case"),
            "step",
        )
    if dx == "125":
        contrast(
            pd.read_csv(
                root / f"return-check-250-8-{arm}-{sub}-{vol}-{layer}-scores.csv"
            )
            .query("stable")
            .set_index("case"),
            "spatial",
        )
s = pd.DataFrame(scores)
p = pd.DataFrame(pairs)
s.to_csv(root / "saline-return.csv", index=False)
p.to_csv(root / "saline-contrast.csv", index=False)
print(s.round(4).to_string(index=False))
print(
    p.query("control!='fixed' or code.str.startswith('ALL')")
    .round(5)
    .to_string(index=False)
)
