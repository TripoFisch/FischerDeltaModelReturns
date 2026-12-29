"""A pure site measurement test. No change to hydraulic transport."""

import json
from pathlib import Path

import numpy as np

from current_transfer import score

HERE = Path(__file__).resolve().parent


def adjust(hist_obs, hist_model, future):
    good = np.isfinite(hist_obs) & np.isfinite(hist_model)
    if good.mean() < 0.75 or hist_model[good].std() == 0 or hist_obs[good].std() == 0:
        return future.copy(), None
    gain = float(hist_obs[good].std() / hist_model[good].std())
    result = future.mean() + gain * (future - future.mean())
    assert np.isclose(result.mean(), future.mean(), rtol=0, atol=1e-10)
    return result, gain


def run():
    rows = {}
    for name in ("oct", "dec"):
        for sid in ("n06010", "n07010"):
            with np.load(HERE / f"current-{name}-{sid}.npz") as a:
                t = a["t"]
                past = t <= a["issue"]
                y, gain = adjust(a["actual"][past], a["raw"][past], a["raw"][~past])
                r = rows[name + sid] = {"gain": gain}
                for k, v in [
                    ("raw", a["raw"][~past]),
                    ("gain_only", y),
                    ("hold", a["hold"][~past]),
                ]:
                    r[k] = score(t[~past], a["actual"][~past], v)
                print(
                    name,
                    sid,
                    gain,
                    [
                        [
                            round(r[key][p], 3)
                            for p in [
                                "rmse",
                                "mae",
                                "sign_agreement",
                                "median_abs_minutes",
                            ]
                        ]
                        for key in ["raw", "gain_only"]
                    ],
                )

    def values(arm, key):
        return np.array([r[arm][key] for r in rows.values()])

    def compare(key):
        return values("gain_only", key) - values("raw", key)

    ok = bool(
        sum(compare("rmse") < 0) >= 3
        and max(compare("rmse") / values("raw", "rmse")) <= 0.05
        and compare("mae").sum() < 0
        and compare("sign_agreement").sum() >= 0
        and np.median(values("gain_only", "median_abs_minutes"))
        <= np.median(values("raw", "median_abs_minutes"))
    )
    print("NY", ok)
    (HERE / "gain.json").write_text(
        json.dumps(
            {"rows": rows, "eligible": ok},
            indent=2,
            allow_nan=False,
            default=lambda x: x.item(),
        )
        + "\n"
    )


if __name__ == "__main__":
    run()
