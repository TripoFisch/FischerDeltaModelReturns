"""Compare thermal signatures conditional on the section losing water."""

import sys
from pathlib import Path
from statistics import mean

import margin
import numpy as np
from inputs import KEYS, SITES, database, readings, save
from score import features, forecast, rmse

NAMES = ("ebb", "multi_ebb", "switched", "tail", *margin.NAMES)


def fraction(history, volume):
    if len(history) < 6 or np.min(history) <= 0 or np.min(volume) <= 0:
        raise ValueError("No continuous history of wet volumes")
    v = np.r_[history[-6:], volume]
    typical = np.median(np.lib.stride_tricks.sliding_window_view(v, 7), axis=1)
    return np.clip((v[:-6] - v[6:]) / typical, 0.0, 1.0)


def predict(features):
    prior, stats = margin.predict(features)
    f = fraction(features["past_volume"], features["volume"])
    share = stats["share"]
    y = features["pair"]
    state = 0.0
    filtered = []
    gain = -np.expm1(-margin.DT / 21600.0)
    for rate in f:
        state += gain * (rate - state)
        filtered.append(state)
    active = prior["margin"] - y
    multi = prior["spectrum"] - y
    if share > 0:
        active /= share
        multi /= share
    delta = {
        "ebb": f * active,
        "multi_ebb": f * multi,
        "switched": np.where(f > 0, share * active, 0.0),
        "tail": filtered * active,
    }
    return {**prior, **{k: y + v for k, v in delta.items()}}, {
        "share": share,
        "max_fraction": float(f.max()),
        "mean_fraction": float(f.mean()),
        "falling_steps": int(np.count_nonzero(f)),
        "clock_steps": len(f),
    }


def signed_scores(out, archive):
    """Keep later measurements out of predict(). Separate diagnostic scoring only."""
    stats = []
    db = database(archive)
    try:
        for d in KEYS:
            _, estimates, t = forecast(d, out / "matched", sys.modules[__name__])
            with np.load(out / "matched" / (d + ".npz")) as f:
                data = {k: f[k] for k in f.files}
            for s, (forecasted, _, _) in estimates.items():
                x = features(data, SITES.index(s))
                measured = readings(db, s, t[0], t[-1])
                if len(measured) < 48:
                    continue
                y = np.array([measured.get(int(i), (np.nan,))[0] for i in t])
                falling = fraction(x["past_volume"], x["volume"]) > 0
                for tag, mask in (("fall", falling), ("other", ~falling)):
                    use = mask & np.isfinite(y)
                    if use.any():
                        errors = {k: rmse((v - y)[use]) for k, v in forecasted.items()}
                        stats.append(
                            {
                                "start": d,
                                "site": s,
                                "phase": tag,
                                "n": int(use.sum()),
                                "rmse": errors,
                            }
                        )
    finally:
        db.close()
    assert sum(a["n"] for a in stats) == 50345
    save(out / "ebb-direction.json", stats)
    for phase in ("fall", "other"):
        group = [r for r in stats if r["phase"] == phase]
        by = {
            k: mean(mean(r["rmse"][k] for r in group if r["start"] == d) for d in KEYS)
            for k in ("pair", "margin", "ebb", "switched", "tail")
        }
        print(phase, len(group), sum(r["n"] for r in group), by)


if __name__ == "__main__":
    signed_scores(*map(Path, sys.argv[1:]))
