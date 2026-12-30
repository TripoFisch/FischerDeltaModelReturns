"""Delayed point forecasts with one target and donor cutoff and fresh controls."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from weather_review import BEFORE, REFERENCE, campaign, finish, load

LAGS = {0: "damped", 1: "delayed1", 2: "delayed2", 4: "delayed4"}


def validate_inputs(meta, d):
    prior = REFERENCE["inputs"][d]
    assert meta["water"] == prior["water"]
    assert meta["cycle"] == prior["cycle"] < meta["issue"]
    for name in ("inputs", "driver", "depth", "derivative", "earlier_past", "thermal"):
        assert len(meta[name]) == 64


def inspect(folder):
    ref = load(BEFORE / "pondchannels.json")["details"]
    controls = {
        k: ("hold" + str(h) if h else "hold", "local" + str(h)) for h, k in LAGS.items()
    }
    raw, out = campaign(folder, "networklag", tuple(LAGS.values()), controls)
    states = {}
    for day, entry in raw["issues"].items():
        info = entry["meta"]
        validate_inputs(info, day)
        assert info["original_deviation"] < 1e-5
        statuses = {}
        for h, m in LAGS.items():
            row = info["lags"][str(h)]
            assert row["cutoff"] == info["issue"] - 3600 * h
            assert set(row["donors"]) <= {
                x["channel"] for x in ref.values() if x["original"]
            }
            if h > 1:
                assert len(row["donors"]) == 0
            fallback = 0
            for s, scores in entry["scores"].items():
                item = row["targets"][s]
                assert h * 3600 <= item["age_s"] <= h * 3600 + 14400
                assert item["count"] == len(
                    [k for k in row["donors"] if k != ref[s]["channel"]]
                )
                if item["count"] < 3:
                    fallback += 1
                    data = dict(zip(raw["methods"], scores["all"][1:], strict=True))
                    assert data[m] == data["local" + str(h)]
            statuses[str(h)] = {
                "donors": len(row["donors"]),
                "target_fallback": fallback,
            }
        states[day] = statuses
    out["coverage"] = states
    return out


if __name__ == "__main__":
    finish("networklag", inspect)
