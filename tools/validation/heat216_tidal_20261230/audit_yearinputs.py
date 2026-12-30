"""Check open-year reconstruction clocks, denominator and air file digests."""

import hashlib
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from records import finish, load


def inspect(folder):
    item = load(folder / "yearinputs.json")
    edge = ROOT.parent / "bay_hybrid_20261228"
    for f, sha in item["files"].items():
        assert hashlib.sha256((edge / f).read_bytes()).hexdigest() == sha
    assert len(item["clocks"]) == 142
    for i, v in enumerate(item["clocks"]):
        t = int(datetime(2024, 7, 1, 8, tzinfo=UTC).timestamp()) + 86400 * i
        assert t == v["start"] == v["cycle"] + 72000
        assert v["cycle"] <= v["latest_modified"] <= t
        assert v["verified_entries"] == 90
    assert (
        len(bytes.fromhex(item["arrays"])) == len(bytes.fromhex(item["original"])) == 32
    )
    assert (
        len(item["groups"]) == 2 and sum(len(v) for v in item["groups"].values()) == 12
    )
    assert item["forecast_times"] == 1629
    assert set(item["methods"]) == {"confidence", "short", "direct"}
    counts = set()
    for v in item["methods"].values():
        assert 0 <= v["max_difference"] < 1e-8
        counts.add(v["pairs"])
    assert len(counts) == 1
    n = counts.pop()
    assert 18 * n <= item["hours"] <= 24 * n
    return {
        "days": n,
        "hours": item["hours"],
        "air_fields": 142 * 45,
        "min_margin": min(v["start"] - v["latest_modified"] for v in item["clocks"]),
        "timely_retrieval": sum(v["receipts_by_issue"] for v in item["clocks"]),
        "active": sum(item["active"]),
        "qualified": sum(item["qualified"]),
    }


if __name__ == "__main__":
    finish("yearinputs", inspect)
