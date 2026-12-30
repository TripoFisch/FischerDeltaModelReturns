"""Check all fresh, delayed and single-channel-removed forecasts."""

import numpy as np
from jointclock import OMIT, cases, donors
from scenes import compose
from targets import U, campaign, each
from tidalreach import metrics

BANDS = ("all", "days_8_14", "changes")
METHODS = ("channel", "hold", "rolling", "physical")


def run():
    raw = {"methods": METHODS, "archive": campaign.ARCHIVE, "issues": {}}
    for d, params, db, source in each():
        prepared = {h: donors(d, params, h) for h in (0, 4)}
        report = {}
        for name, (_, _, idx, y, lead) in source.items():
            frame = compose(db, name, params)
            fc, _notes = cases(frame, name, prepared)
            result = {}
            for h in prepared:
                holding = fc["hold" + str(h)]
                out = {}
                for key in OMIT:
                    rolling, both, volume = fc[str(h) + "_" + key]
                    physical = (both + volume) * 0.5
                    if key == "all":
                        forecasts = np.array(
                            [frame.thermal, holding, rolling, physical]
                        )
                        z = metrics(y, lead, forecasts[:, idx])
                        out[key] = {b: [z[b]["n"], *z[b]["rmse"]] for b in BANDS}
                    else:
                        out[key] = float(np.sqrt(np.mean((physical[idx] - y) ** 2)))
                result[str(h)] = out
            report[name] = result
        raw["issues"][d] = {
            "receipt": params[0]["extended"],
            "issue": params[0]["issue"],
            "sites": report,
        }
    campaign.save(U / "physicalclock.json", raw)


if __name__ == "__main__":
    run()
