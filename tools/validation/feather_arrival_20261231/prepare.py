"""Freeze updated trajectories without opening any future measurement window."""
from pathlib import Path
import argparse
import json
import numpy as np
from contextlib import closing

from fdmr_runner import contest
from replay import december, digest, geometry
from arrival import simulate


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("pairs", "agency", "tracks", "offset", "ledger", "observations", "control", "destination"):
        p.add_argument(key, type=Path)
    args = p.parse_args()
    args.destination.mkdir()
    accepted = {row["origin"]: row for row in json.loads((args.control / "receipt.json").read_text())["runs"]
                if not row["lag"] and "excluded" not in row}
    assert len(accepted) == 26
    frozen = {}
    geom = geometry()
    with closing(contest._read_only(args.ledger.resolve())) as db, closing(
            contest._read_only(args.observations.resolve())) as store:
        for trial in december(args, db, store):
            start = trial["day"]
            meta = accepted[start]
            assert meta["pub"] == trial["pub"]
            path = args.control / (meta["name"] + ".npz")
            assert digest(path) == meta["sha"]
            result, details = simulate(start, trial["records"], geom, trial["guidance"])
            with np.load(path, allow_pickle=False) as f:
                np.testing.assert_array_equal(f["times"], result["times"])
                for site, col in (("GRL", 1), ("FSB", 4)):
                    for method in ("join", "change"):
                        np.testing.assert_array_equal(f[method+"_1.0"][:,col], result[site+"_"+method])
            limits = np.quantile(trial["records"]["FSB"][1], [.1, .9]).tolist()
            file = args.destination / path.name
            np.savez(file, **result)
            frozen[str(start)] = dict(info=details, limits=limits, publication=meta["pub"],
                                      source=meta["sha"], sha256=digest(file),
                                      variability=meta["release_range"], provider_end=meta["end"])
    assert len(frozen) == 26
    (args.destination/"receipt.json").write_text(json.dumps(frozen, allow_nan=False, indent=2)+"\n")
    print("Reproduced join and change controls at both gauges at all", len(frozen), "starts")


if __name__ == "__main__":
    main()
