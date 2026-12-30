"""Partition post-launch errors only. No prediction can use these concurrent residuals."""

import numpy as np
from jointlag import effect
from scenes import compose
from targets import U, campaign, each

MODES = ("channel", "rolling", "physical")


def compare_daily(lead, truth, forecast):
    dates = (lead - 1) // 86400
    errors = forecast - truth
    return {
        str(day + 1): [
            int(np.sum(dates == day)),
            *np.mean(errors[:, dates == day], axis=1).tolist(),
        ]
        for day in np.unique(dates)
    }


def run():
    raw = {"methods": MODES, "archive": campaign.ARCHIVE, "issues": {}}
    for d, params, db, source in each():
        stations = {}
        for name, (base, _, idx, y, lead) in source.items():
            frame = compose(db, name, params)
            cases, _ = effect(frame, name)
            mixed = (cases["joint"] + cases["volume"]) * 0.5
            prediction = np.array([base["channel"], base["rolling"], mixed])[:, idx]
            error = prediction - y
            stations[name] = {
                "n": len(y),
                "rmse": np.sqrt(np.mean(error**2, axis=1)).tolist(),
                "days": compare_daily(lead, y, prediction),
            }
        raw["issues"][d] = {
            "issue": params[0]["issue"],
            "receipt": params[0]["extended"],
            "stations": stations,
        }
    campaign.save(U / "coherentbias.json", raw)


if __name__ == "__main__":
    run()
