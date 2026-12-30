"""Check acceptance and the measured consequences of geographic exclusion."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(p):
    return json.loads(p.read_bytes())


def inspect(folder):
    a = load(folder / "rri.json")
    ref = load(ROOT / "pondchannels.json")
    assert a["assessment"] == ref["details"]["RRI"]
    assert a["shape"] == ref["shape"] and len(a["source"]) == 64
    assert (
        a["overlay"]
        == hashlib.sha256(
            (ROOT.parents[2] / "regions/sf-bay-delta/overlays.toml").read_bytes()
        ).hexdigest()
    )
    info = a["assessment"]
    assert not info["eligible"] and not info["coordinates"]
    assert a["location"]["original_horizontal_datum"] == "NAD83"
    assert (
        a["location"]["horizontal_positional_accuracy"] == "Accurate to + or - 1 min."
    )
    checks = {
        "identity": a["verified_equivalent"],
        "precision": max(a["one_minute_m"]) < 500,
    }
    for k, r in a["positions"].items():
        assert abs(r["fraction"] * info["length_m"] - r["hydraulic_m"]) < 1e-6
        assert r["near"][0] == [r["line_gap_m"], info["channel"]]
        checks[k] = (
            r["line_gap_m"] <= 500
            and abs(r["hydraulic_m"] - info["position_m"]) <= 0.1 * info["length_m"]
        )
    scores = load(ROOT / "pondchannels-checks.json")
    return {
        "passes": all(checks.values()),
        "criteria": checks,
        "temperature": scores["unfiltered"]["results"]["all"]["site"]["RRI"],
        "n": sum(x["stations"]["RRI"]["n"] for x in ref["issues"].values()),
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    a = inspect(ROOT)
    assert a == load(ROOT / "rri-checks.json")
    print("RRI", a)
