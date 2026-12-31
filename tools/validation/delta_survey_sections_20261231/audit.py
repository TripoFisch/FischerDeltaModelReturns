"""Check field and benchmark receipts using only the published study files."""
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "delta_channel_sampling_20261231"


def read(path):
    return json.loads(path.read_bytes())


def check():
    locked = read(HERE / "section-lock.json")
    earlier = read(PRIOR / "sealed.json")
    for name, sha in locked["dependencies"].items():
        directory = PRIOR if name == "sealed.json" else HERE
        assert hashlib.sha256((directory / name).read_bytes()).hexdigest() == sha
    for key, case in locked["cases"].items():
        assert case["prior"] == earlier["runs"][key]["sha256"]
        assert case["inventory"] == earlier["runs"][key]["relative_inventory_residual"]
        terminal = case["terminal"]
        assert terminal["node"] == 151 and terminal["max_difference_m3_s"] < 1e-5
        drain = terminal["external"]["bc_151"]
        assert abs(drain["max_m3_s"] - drain["min_m3_s"]) < 1e-7

    survey = read(HERE / "survey.json")["cross_sections"]
    results = read(HERE / "scores.json")
    original = {}
    with (PRIOR / "station-errors.csv").open() as f:
        for row in csv.DictReader(f):
            original[(row["site"], row["case"], row["band"], row["arm"])] = row
    records = defaultdict(dict)
    with (HERE / "section-errors.csv").open() as f:
        for r in csv.DictReader(f):
            s, k, b, a = [r[name] for name in ("site", "case", "band", "arm")]
            assert survey[s]["planes"][r["level"]]["status"] == "accepted"
            if a in ("channel", "cell", "qual", "persistence"):
                assert r["rms"] == original[(s, k, b, a)]["rms"]
            assert a not in records[r["level"], s, k, b]
            records[r["level"], s, k, b][a] = r
    for level in ("mid", "low", "high"):
        data = [v for (h, s, k, b), v in records.items() if level == h and b == "full"]
        for a in ("channel", "cell", "mapped_cell", "footprint"):
            stats = results[level + "/full/all"][a]
            assert len(data) == stats["n"]
            assert abs(mean(float(d[a]["rms"]) for d in data) - stats["rms"]) < 1e-5
        print(level, len(data), "verified")


if __name__ == "__main__":
    check()
