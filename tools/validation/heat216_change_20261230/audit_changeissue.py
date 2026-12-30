"""Require the source, issue and support of every prior weather replay."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from point_stats import ROOT, close, load


def inspect(folder):
    raw = load(folder / "changeissue.json")
    prior = load(ROOT / "changeforcing.json")["issues"]
    assert raw.keys() == prior.keys()
    n = blocked = 0
    maximum = 0.0
    for d, r in raw.items():
        f = prior[d]["physics"]["serial_mean"]
        assert r["issue"] == f["issue"] and r["cycle"] == f["cycle"]
        assert r["cycle"] <= r["release"] < r["issue"]
        assert r["through"] == r["issue"] + 900 * r["n"] and r["n"] == f["quarters"]
        assert r["through"] <= r["bracket"] < r["through"] + 10800
        assert r["driver"] == f["air_sha"] and r["receipt_missing"] == [
            "history",
            "weather",
        ]
        assert (
            r["blocked"] == 18
            and 0 <= r["persistence"] <= 1
            and max(r["errors"]) < 1e-9
        )
        n += r["n"]
        blocked += r["blocked"]
        maximum = max(maximum, *r["errors"])
    return {
        "quarters": n,
        "blocked": blocked,
        "max_error": maximum,
        "unverified": len(raw),
    }


if __name__ == "__main__":
    close("changeissue", inspect)
