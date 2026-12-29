"""Select using the original fixed starts before scoring alternate vintages."""

from unittest.mock import patch
import json
import hashlib
import sys
import numpy as np

import air_response as trial
import air_exchange as learned
from noaa_air import HERE
from alternate_cycles import DATES

PRIMARY_FILES = (
    "air_response.py",
    "air_exchange.py",
    "noaa_air.py",
    "air_history.py",
    "alternate_cycles.py",
    "weather_transfer.py",
    "climate-lock.json",
    "air-weights.json",
    "air-response.json",
    "air-exchange.json",
    "air-vintages.json",
    "air-history.json",
)


def lock():
    rank = {}
    for fname in ("air-response", "air-exchange"):
        raw = learned.read(fname + ".json")
        earlier = [z for k, z in raw.items() if not k.startswith("event")]
        assert len(earlier) == 6 and all(z["complete"] >= 8 for z in earlier)
        for key in earlier[0]["checks"]:
            n = sum(v["checks"][key]["safe"] for v in earlier)
            changes = []
            for seq in earlier:
                r = seq["stats"]["whole"]
                assert r[key]["n"] == r["seasonal"]["n"]
                changes.append(r[key]["rmse"] / r["seasonal"]["rmse"] - 1.0)
            rank[key] = dict(
                qualified=n == 6, passes=n, mean=float(np.mean(changes)), family=fname
            )
    winner = min(
        rank, key=lambda name: (not rank[name]["qualified"], rank[name]["mean"], name)
    )
    digest = {
        k: hashlib.sha256((HERE / k).read_bytes()).hexdigest() for k in PRIMARY_FILES
    }
    return dict(selected=winner, results=rank, inputs=digest)


def seal():
    new = lock()
    with (HERE / "air-choice.json").open("x") as f:
        json.dump(new, f, indent=1, allow_nan=False)
    print(new["selected"], new["results"][new["selected"]])


def evaluate():
    chosen = learned.read("air-choice.json")
    assert chosen == lock()
    key = chosen["selected"]
    print(key, chosen["results"][key])
    records = learned.read("air-alternate.json")
    counts = {}
    primary = chosen["results"][key]["family"] == "air-response"
    model = (
        trial.predict
        if primary
        else learned.factory(
            learned.read("air-weights.json"), learned.read("air-recent.json"), counts
        )
    )
    modes = trial.MODES if primary else learned.ARMS
    # Keep only the registered method and two reference predictions.
    indices = [modes.index(k) for k in ("solar", "seasonal", key)]

    def predictor(*args):
        with patch.object(trial, "MODES", modes):
            return model(*args)[:, :, indices]

    out = {}
    with (
        patch.object(trial, "STARTS", DATES),
        patch.object(trial, "MODES", ("solar", "seasonal", key)),
        patch.object(trial, "predict", predictor),
    ):
        for label in ("rivers", "interior"):
            for year in (2023, 2024, 2026):
                r = out[f"{year}-{label}"] = trial.grade(year, records, label)
                print(year, label, r["complete"], r.get("checks"))
    trial.put("air-transfer.json", dict(selected=key, groups=out, activity=counts))


if __name__ == "__main__":
    if sys.argv[1] == "lock":
        seal()
    else:
        evaluate()
