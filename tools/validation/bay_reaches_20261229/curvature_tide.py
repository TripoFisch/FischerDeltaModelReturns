"""Independent gate-level, timing and flow scores on a matched clock."""

from path_score import load, lag, MC
import gate_scores as gs
from sherman import SCR, HERE
from meter_ec import digest
import numpy as np, pandas as pd, json, os


def run():
    rows = []
    for c in os.environ["CASES"].split():
        t, obs, ref, extra = load(c)
        with np.load(MC / (c + "-checked.npz")) as x:
            np.testing.assert_array_equal(x["t"][1:], t)
            q = x["NSL20"][1:] * gs.CFS
        for mode in ("straight", "curve", "gentle"):
            with np.load(SCR / f"{c}-{mode}-levels.npz") as p:
                stage = p["stage"]
            assert (
                digest(stage)
                == json.loads((HERE / f"{c}-{mode}check-identity.json").read_text())[
                    "stage"
                ]
            )
            d = stage[2::3]
            np.testing.assert_array_equal(t, d[:, 0])
            if mode == "straight":
                with np.load(MC / c / (c + "-base-monitor.npz")) as b:
                    np.testing.assert_array_equal(d[:, :7], b["stages"][2::3, :7])
                np.testing.assert_array_equal(d[:, 7], ref["own"]["CSE"])
            for j, site in [
                (1, "river_side"),
                (2, "marsh_side"),
                (3, "NSL"),
                (7, "CSE"),
                (6, "NSLflow"),
            ]:
                pred = d[:, j] if j != 6 else d[:, j] * gs.CFS
                target = obs[site] if j != 6 else q
                mask = np.isfinite(pred + target)
                assert mask.sum() >= 400
                residual = pred[mask] - target[mask]
                r = dict(
                    case=c,
                    mode=mode,
                    site=site,
                    n=mask.sum(),
                    rmse=np.sqrt(np.mean(residual**2)),
                    bias=residual.mean(),
                    center=residual.std(),
                )
                if j < 6:
                    keep = mask & np.isfinite(obs["CSE"] + d[:, 7])
                    phase = lag(t[keep], d[keep, 7], pred[keep])["minutes"]
                    refphase = lag(t[keep], obs["CSE"][keep], target[keep])["minutes"]
                    r.update(
                        phase=phase,
                        observed=refphase,
                        error=abs(phase - refphase),
                        head=(pred - target + obs["CSE"] - d[:, 7])[keep].std(),
                    )
                rows.append(r)
    result = pd.DataFrame(rows)
    result.to_csv(HERE / "curvature-tide.csv", index=False)
    print(
        result.groupby(["site", "mode"])[["rmse", "center", "error", "head"]]
        .mean()
        .round(4)
    )


if __name__ == "__main__":
    run()
