"""Distinguish alternate contact from interior pools in repeat imagery."""

import json
import sys
from pathlib import Path

import numpy as np
from acquire import SUB, D
from connect import front, isolated
from memory import painting
from scipy.ndimage import label
from score import assemble, save
from transfer import errors, observations


def replay(source, target, out):
    sensors, _ = observations(source, target)
    training, bed, _ = assemble(source, (1998, 2006, 2011))
    bed = bed[SUB]
    old = json.loads((D / "positions.json").read_bytes())
    cases = json.loads((D / "transfer.json").read_bytes())
    rows = {}
    stats = {}
    for year, train in old["training"].items():
        dated = {str(d): v[0][SUB] for d, v in training.items() if str(d)[:4] != year}
        for key in ["gauged", "extra"]:
            photos = np.stack([dated[t] for t in train[key]])
            valid = (photos & 59) == 0
            hits = ((photos & 128) != 0) & valid
            rate = np.divide(
                hits.sum(axis=0),
                valid.sum(axis=0),
                out=np.zeros_like(bed),
                where=valid.sum(axis=0) > 0,
            )
            seeds = {
                "diagonal": np.zeros_like(bed, dtype=bool),
                "pools": (rate == 1) & (valid.sum(axis=0) >= 2),
                "strict": hits.all(axis=0),
                "control": np.zeros_like(bed, dtype=bool),
            }
            stats[year + "-" + key] = {k: int(v.sum()) for k, v in seeds.items()}
            for tag, seed in seeds.items():
                rank = front(bed, rate, "north", seed, tag == "diagonal")
                for d, case in cases["65"].items():
                    if d[:4] != year:
                        continue
                    wet = painting(rank, case["fractions"]["q0"])
                    parts, _ = label(
                        wet, structure=np.ones((3, 3)) if tag == "diagonal" else None
                    )
                    allowed = np.unique(np.r_[parts[0, :50], parts[seed]])
                    assert not (wet & ~np.isin(parts, allowed)).any()
                    pools = isolated(wet)
                    obs = sensors[d]
                    result = {}
                    for mode in ("all", "nir", "swir"):
                        good = obs["ok"] if mode == "all" else obs["joint"]
                        truth = obs["flag"] if mode == "all" else obs[mode]
                        fp, fn = errors(wet, truth, good)
                        result[mode] = [
                            fp,
                            fn,
                            int((pools & good).sum()),
                            int((pools & good & truth).sum()),
                        ]
                        if tag == "control":
                            assert (
                                result[mode]
                                == old["dated"][d]["estimated"][key + "-north"][mode]
                            )
                    rows.setdefault(d, {})[key + "-" + tag] = result
    scores = {}
    for th, days in cases.items():
        scores[th] = {}
        for method in next(iter(rows.values())):
            scores[th][method] = {
                g: float(
                    100
                    * np.mean(
                        [
                            sum(rows[d][method][g][:2]) / v["groups"][g]["n"]
                            for d, v in days.items()
                        ]
                    )
                )
                for g in ("all", "nir", "swir")
            }
    save(out, "pools.json", {"seeds": stats, "dates": rows, "metrics": scores})


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    replay(*map(Path, sys.argv[1:]))
