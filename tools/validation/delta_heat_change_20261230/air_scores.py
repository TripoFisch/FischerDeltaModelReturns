"""Pair completed weather replays to pinned controls and every available measurement."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pairing
from air_trial import KEYS, MODES
from judge import checks
from memory import SITES, digest
from validate import load, summarize

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "delta_heat_renewal_20261230" / "results.json"
CONTROLS = ("base", "C", "CL")


def assemble(root, out, d, variants, prior):
    meta = {k: prior[k] for k in ("issue", "water", "cycle", "full_h", "driver_sha256")}
    meta["trials"] = {}
    raw = prior["runs"]["C"]
    with np.load(root / "heatrenewal" / (d + ".npz")) as control:
        assert list(control["sites"]) == list(SITES)
        arrays = {k: control[k] for k in ("times", "sites", *CONTROLS)}
    for mode in variants:
        p = out / mode / (d + "-C.json")
        trial = load(p)
        assert trial["budget"]["relative_error"] < 1.0e-7
        assert all(raw[k] == v for k, v in trial.items() if k not in ("budget", "array"))
        assert trial["array"] == digest(p.with_suffix(".npz"))
        with np.load(p.with_suffix(".npz")) as f:
            for field in ("times", "sites"):
                np.testing.assert_array_equal(f[field], arrays[field])
            assert np.isfinite(f["future"]).all()
            arrays[mode] = f["future"]
        meta["trials"][mode] = {"budget": trial["budget"], "array": trial["array"]}
    np.savez(out / (d + ".npz"), **arrays)
    (out / (d + ".json")).write_text(json.dumps(meta, allow_nan=False) + "\n")


def run(root, db, out, variants=MODES):
    old = load(PRIOR)
    for d in KEYS:
        assemble(root, out, d, variants, old["issues"][d]["meta"])
    methods = (*CONTROLS, *variants)
    with patch.object(pairing, "WINDOWS", KEYS), patch.object(pairing, "MODES", methods):
        data = pairing.summary(out, db)
    assert data["lead"]["all"]["n"] == 50954 and data["common"]["all"]["n"] == 50345
    for d, rec in data["issues"].items():
        for band, sites in rec["metrics"].items():
            for s, r in sites.items():
                for key in (*CONTROLS, "hold"):
                    assert r.get(key) == old["issues"][d]["metrics"][band][s].get(key)
    regions = summarize({d: r["metrics"]["all"] for d, r in data["issues"].items()}, methods)
    data["regions"] = regions
    data["checks"] = {}
    for m in variants:
        a = checks(data, m, "CL")
        b = checks(data, m, "base")
        safe = max(*b["site"].values(), *b["lead"].values(), b["september_rvb"]) <= 1.05
        both = all(regions[k]["mean"][m] < regions[k]["mean"]["CL"] for k in ("west", "inland"))
        sites = sum(n < 1 for n in a["site"].values())
        data["checks"][m] = {
            "CL": a,
            "base": b,
            "sites": sites,
            "both": both,
            "passed": a["passed"] and safe and both and sites >= 4,
        }
    print(data["lead"]["all"]["equal"])
    print(data["common"]["all"]["equal"])
    print(
        {
            m: (r["CL"]["wins"], r["CL"]["september_rvb"], r["sites"], r["passed"])
            for m, r in data["checks"].items()
        }
    )
    print({k: r["rmse"] for k, r in data["issues"]["09-18"]["metrics"]["all"]["RVB"].items()})
    name = "air.json" if variants == MODES else "partial.json"
    (out / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), tuple(sys.argv[4:]) or MODES)
