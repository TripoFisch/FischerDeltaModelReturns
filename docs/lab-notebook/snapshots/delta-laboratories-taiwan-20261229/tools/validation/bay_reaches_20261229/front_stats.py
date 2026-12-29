"""Common speed errors. One row per setting. No aggregation across laboratories."""

from pathlib import Path
import pandas as pd, numpy as np
from scipy.stats import spearmanr
from taiwan import recover
from roma import H, G, ROME
from pathlib import Path

here = Path(__file__).resolve().parent


def metrics(d, label, rows):
    speed = d.speed.values
    ref = d.reference.values
    err = speed - ref
    rank = spearmanr(speed, ref).statistic if np.ptp(speed) > 1.0e-12 else np.nan
    ok = d.ok.sum() if "ok" in d and d.ok.notnull().any() else None
    rows.append(
        dict(
            **label,
            count=len(d),
            mae=np.mean(abs(err)),
            bias=err.mean(),
            mean_pct=np.mean(err / ref) * 100,
            rmse=np.sqrt(np.mean(err**2)),
            rank=rank,
            in_range=ok,
        )
    )


def groups(data, label, cols, rows):
    for keys, d in data.groupby(cols):
        if not isinstance(keys, tuple):
            keys = (keys,)
        metrics(d, dict(**label, **dict(zip(cols, keys))), rows)


def labs():
    rows = []
    for key in ["suite", "film", "scales"]:
        data = pd.read_csv(here / f"rome-{key}.csv")
        groups(
            data,
            dict(lab="rome", arm=key),
            ["dx", "detection", "skip"]
            + (["layers", "setting"] if key == "suite" else ["scale", "ci", "buffer"]),
            rows,
        )
    data = pd.DataFrame(ROME, columns=["rho", "nt", "dist", "reference", "F"])
    for mode, f in [("inviscid", 0.50), ("empirical", 0.46)]:
        data["speed"] = f * np.sqrt(G * H * (data.rho / 1000 - 1))
        metrics(data, dict(lab="rome", arm=mode), rows)
    src, obs = recover()
    for key in ["native", "prototype", "middle", "fine", "large", "quart", "coarse"]:
        data = pd.read_csv(here / f"jhr-{key}.csv").rename(columns={"in_range": "ok"})
        data["reference"] = data.case.map(lambda v: obs[v]["v"])
        groups(
            data,
            dict(lab="tai", arm=key),
            ["mode", "dx", "scale", "detector", "start"],
            rows,
        )
    d = pd.read_csv(here / "jhr-native-energy.csv").rename(
        columns={"range_ok": "ok", "v": "speed"}
    )
    d["reference"] = d.case.map(lambda v: obs[v]["v"])
    groups(d, dict(lab="tai", arm="closed"), ["mode"], rows)
    frame = pd.DataFrame(rows)
    frame.to_csv(here / "front-stats.csv", index=False)
    print(
        frame.query("arm in ('inviscid','empirical','closed')")[
            ["lab", "arm", "mode", "mae", "mean_pct", "in_range", "rank"]
        ]
    )


def series():
    src, obs = recover()
    rows = []
    for f in sorted(here.glob("turn-*.csv")):
        if f.stem.endswith(("-part", "-tracks")):
            continue
        _, lab, n, arm = f.stem.split("-")
        if lab not in ("rome", "tai"):
            continue
        data = pd.read_csv(f).rename(columns={"within": "ok"})
        data["reference"] = data.speed - data.err
        if lab == "tai":
            data["reference"] = data.case.map(lambda x: obs[x]["v"])
        groups(data, dict(lab=lab, arm=arm, grid=n), ["detector", "early"], rows)
    a = pd.DataFrame(rows)
    a.to_csv(here / "turn-statistics.csv", index=False)
    print(
        a.query("detector=='tip' and early")[
            ["lab", "arm", "grid", "mae", "mean_pct", "in_range", "rank"]
        ]
        .round(5)
        .to_string(index=False)
    )


if __name__ == "__main__":
    labs()
    series()
