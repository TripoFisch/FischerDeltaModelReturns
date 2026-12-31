"""Generate hydraulic perturbations on three open starts before scoring gauges."""
import argparse
import json
from pathlib import Path
import numpy as np

from fork_project import DATES, SITES, OLD
from shear_score import get, digest, X, CASES
from impedance import advance, OPTIONS, SITES as BRANCHES

RECEIPTS = {
    "09-03": "66e04ef275e43da89ac70c2102e8482076769cf43a0fe293f915149374b92d6e",
    "10-03": "8b3b9038682bc70997da75b5e04fce8a10abd4d71083c4a74cc078491e4fd9d6",
    "11-02": "d4f2c4e26dfc9eb85641ba508c688de4f7b7c4c72ab38cd225a6c868566ac3b9",
}
SURVEY = OLD.parent / "bay_channel_shapes_20261228" / "forks.json"


def project(day, survey, source, destination):
    label = DATES[day]
    checksum = digest(X / "turnerfork" / (day + ".npz"))
    if checksum != RECEIPTS[day]:
        raise ValueError("Projection mismatch")
    net, q, _ = get(day)
    keys = list(net["codes"])
    keep = np.array([keys.index(code) for code in SITES.values()])
    subset = np.array([keys.index(SITES[s]) for s in BRANCHES])
    original = source / (label + ".npz")
    metadata = json.loads(original.with_suffix(".json").read_bytes())
    assert metadata["water_sha256"] == CASES[day]["water_sha256"]
    assert metadata["channels"] == SITES
    test = OLD / ("seasonbend-" + label + "-control.npz")
    assert digest(test) == metadata["archive_sha256"]
    with np.load(original, allow_pickle=False) as stored, np.load(test, allow_pickle=False) as controls:
        data = {n: stored[n] for n in ("t", "base", "dsm", "earlier")}
        np.testing.assert_array_equal(net["clock"], stored["t"])
        np.testing.assert_array_equal(net["clock"], controls["t"][3::3])
        np.testing.assert_allclose(q[3::3, keep], data["base"][:, :, 0], atol=1.e-10)
        idx = [list(controls["ids"]).index(s) for s in SITES.values()]
        for key, series in (("dsm", ("ref", "ref_z")), ("earlier", ("q", "z"))):
            for col, name in enumerate(series):
                np.testing.assert_array_equal(data[key][:, :, col], controls[name][3::3, idx].mean(axis=2, dtype=float))
    checks = {}
    for mode in OPTIONS:
        change, checks[mode] = advance(net, q, keep, subset, survey, mode)
        data[mode] = data["base"] + change
        checks[mode]["max_change"] = abs(change).max(axis=(0, 1)).tolist()
    out = destination / (label + ".npz")
    np.savez(out, **data)
    return dict(source=digest(original), field=checksum, water=metadata["water_sha256"],
                reference=metadata["archive_sha256"], predictions=digest(out), closure=checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    sha = digest(SURVEY)
    assert sha == "5a94b08b8e2f930c5808e32b42472cfc195e815fd8045f800baef204b1cfcd0a"
    survey = json.loads(SURVEY.read_bytes())
    args.destination.mkdir()
    report = dict(survey=sha, branches=BRANCHES, cases={})
    for day, name in DATES.items():
        report["cases"][name] = project(day, survey, args.source, args.destination)
        print(name, "passed closure", flush=True)
    (args.destination / "receipt.json").write_text(json.dumps(report, allow_nan=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
