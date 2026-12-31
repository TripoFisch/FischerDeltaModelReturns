"""Report direction and station diagnostics separately from the locked ranking."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np

from compare import readings
from seal import CASES, STATIONS, digest, read, require


def splits(archive, locked):
    meta = read(locked / "sealed.json")
    mapping = read(STATIONS)["mapping"]
    for key in CASES:
        path = locked / (key + ".npz")
        spec = meta["runs"][key]
        require(digest(path) == spec["sha256"], "changed forecast")
        with np.load(path) as f:
            fc = {k: f[k] for k in f.files}
        _, obs, _ = readings(archive, key, fc, mapping, spec["issue"])
        for j, site in enumerate(fc["sites"]):
            link = mapping[site]
            assignment = max(link[side].get("assignment_m", np.inf) for side in ("model", "reference"))
            valid = np.isfinite(obs[:, j])
            hours = len(set(np.flatnonzero(valid) // 4))
            if not link["eligible"] or assignment > 300 or hours < .8 * len(valid) / 4:
                continue
            q = fc["flow"][:, j]
            crossing = np.r_[False, q[1:] * q[:-1] < 0]
            classes = dict(positive=q > 0, negative=q < 0, zero=q == 0, sign_change=crossing)
            for label, selected in classes.items():
                mask = valid & selected
                record = dict(case=key, site=str(site), channel=link["channel"], cohort=link["cohort"],
                              flow_sign=label, available=int(selected.sum()), measured=int(mask.sum()))
                for arm in ("channel", "legacy", "cell", "linear", "direction", "projected"):
                    r = (fc[arm][:, j] - obs[:, j])[mask]
                    record[arm] = round(float(np.sqrt(np.mean(r**2))), 6) if len(r) else None
                yield record


def write_rows(archive, locked, path):
    rows = list(splits(archive, locked))
    with path.open("x", newline="") as f:
        table = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        table.writeheader()
        table.writerows(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "locked", "path"):
        p.add_argument(name, type=Path)
    write_rows(**vars(p.parse_args()))
