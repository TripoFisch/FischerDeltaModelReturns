"""Diagnose paired EC errors without moving a station or imputing observations.

Run in an isolated guest environment using the existing case clocks. Inputs are
the unmodified 43-site archive and the matched QUAL package. No gauge position
is selected by this program. Clock searches are diagnostics, never forecasts.
"""

from pathlib import Path
import os, hashlib, json
import numpy as np
import pandas as pd
import qual

PCT = "Sacramento R at Port Chicago"
CASES = "aug19 sep03 oct03 oct18 nov02 nov19".split()
FR = Path(os.environ["FR"])
TR = Path(os.environ["TR"])
HY = Path(os.environ["HY"])
BAY = Path(os.environ["BAY"])
HIST = Path(os.environ["RESEARCH"]) / "hypothesis"
BANDS = {
    "whole": (0, 336),
    "d1-2": (0, 48),
    "d3-5": (48, 120),
    "d6-10": (120, 240),
    "d11-14": (240, 336),
    "week2": (168, 336),
    "d14": (312, 336),
    "week1": (0, 168),
    "five": (0, 120),
}


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def baseline(c):
    with np.load(TR / (c + "-margin.npz")) as z:
        return z["t"], z["y"]


def actual(c):
    with np.load(FR / (c + "-observed.npz")) as z:
        t, y = baseline(c)
        assert np.array_equal(z["t"], t) and np.all(np.diff(t) == 900)
        assert y.shape == z["actual"].shape == (len(t), 43)
        assert np.isfinite(y).all() and y.min() >= 0
        return t, z["names"].tolist(), z["actual"], z["hold"], y


def split(x, y):
    ix = np.arange(len(y))
    ok = np.isfinite(x + y)
    if ok.sum() < 24:
        return None
    # Decompose the error, not the raw EC series. Missing samples stay in
    # their own time blocks and receive no contribution to either sum.
    e = (x - y)[ok]
    bins = ix[ok] // 100
    sizes = np.bincount(bins)
    means = np.bincount(bins, weights=e) / np.maximum(1, sizes)
    slow = float(np.sum(means**2 * sizes))
    fast = float(np.sum((e - means[bins]) ** 2))
    total = float(e @ e)
    assert np.isclose(slow + fast, total, rtol=1e-10)

    def lagged(k):
        a = ix[(ix + k >= 0) & (ix + k < len(ix))]
        a = a[np.isfinite(x[a + k] + y[a])]
        return np.sqrt(np.mean((x[a + k] - y[a]) ** 2)) if len(a) else np.nan

    # For the lag search use a common interior population at every lag.
    core = ix[(ix >= 12) & (ix < len(y) - 12) & np.isfinite(y)]
    core = core[np.all(np.isfinite(x[core[:, None] + np.arange(-12, 13)]), axis=1)]
    if len(core) >= 24:
        scores = np.sqrt(
            np.mean(
                (x[core[:, None] + np.arange(-12, 13)] - y[core, None]) ** 2, axis=0
            )
        )
        shift = int(scores.argmin() - 12) * 15
        best = scores.min()
        common = scores[12]
    else:
        shift = best = common = np.nan
    return dict(
        n=len(e),
        actual=y[ok].mean(),
        model=x[ok].mean(),
        bias=e.mean(),
        rmse=np.sqrt(total / len(e)),
        slow=np.sqrt(slow / len(e)),
        fast=np.sqrt(fast / len(e)),
        share=slow / total if total else np.nan,
        early=lagged(-1),
        late=lagged(1),
        n_common=len(core),
        best_shift=shift,
        best=best,
        common=common,
    )


def main():
    rows = []
    mapped = []
    manifest = {}
    stations, pairs, proof = qual.verify()
    assert len(proof) == 53
    for c in CASES:
        t, names, y, hold, water = actual(c)
        for f in (
            TR / (c + "-margin.npz"),
            FR / (c + "-observed.npz"),
            HY / (c + "-survey.json"),
        ):
            manifest[str(f.relative_to(FR.parent))] = digest(f)
        for j, name in enumerate(names):
            r = split(water[:, j], y[:, j])
            if r:
                rows.append(dict(date=c, model_type="Sturgeon", site=name, **r))
        p = json.loads((HY / (c + "-survey.json")).read_text())["positions"]["PCT"]
        rep = p["cases"]["DWR 2026 PCT66"]
        mapped.append(
            dict(
                date=c,
                nominal_x=p["nominal"],
                km66_x=rep["x"],
                survey_reference=p["reference"]["rmse"],
                map66=rep["score"]["rmse"],
                held=p["hold"]["rmse"],
            )
        )
        if c not in pairs:
            continue
        tt, o, d, _, indices = pairs[c]
        assert np.array_equal(tt, t)
        for k, site in enumerate(stations):
            obs = np.where(np.isfinite(d[:, k]), o[:, k], np.nan)
            for variant, model in [
                ("paired Sturgeon", water[:, indices[k]]),
                ("paired QUAL", d[:, k]),
            ]:
                r = split(model, obs)
                rows.append(dict(date=c, model_type=variant, site=site, **r))
    a = pd.DataFrame(rows)
    b = pd.DataFrame(mapped)
    a.to_csv("source-errors.csv", index=False, float_format="%.11g")
    b.to_csv("source-geometry.csv", index=False, float_format="%.11g")
    manifest["matched-evidence.tar.gz"] = qual.DIGEST
    Path("source-receipts.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(
        a[a.site == PCT][
            [
                "date",
                "model_type",
                "n",
                "bias",
                "rmse",
                "slow",
                "fast",
                "share",
                "best_shift",
                "common",
                "best",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )
    print(b.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
