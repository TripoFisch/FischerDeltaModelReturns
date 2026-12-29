"""Uniform summaries covering every completed grid. Preserve old summaries."""

from taiwan import recover, H, G
from roma import ROME
from pathlib import Path
import pandas as pd, numpy as np
from unittest.mock import patch
import front_stats, delft

here = Path(__file__).resolve().parent


def main():
    old = pd.DataFrame.to_csv

    def output(frame, path, *args, **kwargs):
        if path.name == "delft-analysis.csv":
            pd.testing.assert_frame_equal(
                frame,
                pd.read_csv(path),
                check_dtype=False,
                check_like=True,
                check_index_type=False,
            )
            return
        assert path.name in ("turn-statistics.csv", "delft-scores.csv")
        return old(frame, here / ("all-" + path.name), *args, **kwargs)

    class Tracks:
        def glob(self, pattern):
            return [k for k in here.glob(pattern) if k.name != "turn-statistics.csv"]

        def __truediv__(self, name):
            return here / name

    with (
        patch.object(pd.DataFrame, "to_csv", output),
        patch.object(front_stats, "here", Tracks()),
    ):
        front_stats.series()
        delft.review()
    source, target = recover()
    results = []
    checks = []
    for lab in ("rome", "tai", "delft"):
        for path in sorted(here.glob("turn-" + lab + "-*.csv")):
            if path.name.endswith(("-tracks.csv", "-part.csv")):
                continue
            d = pd.read_csv(path)
            t = d.drop_duplicates("case")
            checks.append(
                dict(
                    path=path.name,
                    n=len(t),
                    energy=t.excess.max(),
                    salt=t.scalar.max(),
                    div=t["div"].max(),
                    cfl=t.courant.max(),
                    low=t.low.min(),
                    high=t.high.max(),
                )
            )
            if lab != "tai":
                continue
            for e in d[(d.detector == "tip") & d.early].itertuples():
                x = source[e.case]
                r = target[e.case]
                results.append(
                    dict(
                        case=e.case,
                        grid=e.grid,
                        option=e.option,
                        mean=x["mean"],
                        maximum=x["lo"],
                        upper=(1 - x["h"]) * x["up"] / x["mean"],
                        phi=r["phi"],
                        expected=r["v"],
                        err=e.err,
                        speed=e.speed,
                        inside=e.within,
                    )
                )
    assert len(checks) == 45 and len(results) == 750
    pd.DataFrame(checks).to_csv(here / "all-integrity.csv", index=False)
    pd.DataFrame(results).to_csv(here / "all-density.csv", index=False)
    rows = []
    for lab in ("rome", "tai"):
        for F in (0.46, 0.5):
            ref = [(j + 1, r[0] / 1000.0 - 1, r[3]) for j, r in enumerate(ROME)]
            if lab == "tai":
                ref = [(k, x["mean"], target[k]["v"]) for k, x in source.items()]
            for j, b, y in ref:
                speed = F * np.sqrt(G * H * b)
                rows.append(
                    dict(
                        lab=lab,
                        F=F,
                        case=j,
                        velocity=speed,
                        expected=y,
                        error=speed - y,
                    )
                )
    pd.DataFrame(rows).to_csv(here / "all-front.csv", index=False)


if __name__ == "__main__":
    main()
