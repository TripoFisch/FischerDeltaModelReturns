"""Apply the existing six-minute masks to both probes and retain the pairs."""

from unittest.mock import patch

import inlet
import numpy as np
from gates import OUT, read
from storm import KB
from support import save
from traces import pack


def score(event, scale):
    base, frozen = inlet.inputs()
    sea = (
        inlet.continuation(frozen, "wave")
        if event == "sandy"
        else inlet.level(event, "8531680")
    )
    t, plain, _ = inlet.run(base, event, sea)
    y = inlet.interpolate(inlet.usgs(event, KB), t, 360)
    mask = np.isfinite(inlet.storm.wind(event, list(inlet.storm.paths())[:1], t))

    def paired(m):
        rise = np.where(mask, np.array(m) - plain[KB], np.nan)
        with patch.object(inlet.storm, "wind", return_value=rise):
            stats = inlet.compare(base, event, KB, t, plain[KB])
        return dict(stats, trace=pack(np.where(mask, y, np.nan), m))

    key = f"{event}_{scale}"
    anchor = read(next(OUT.glob(f"ocean_*_{key}.json")).stem)
    old = paired(np.array(read("section_" + key)["coarse"])[240:, 0])
    assert old["wind"] == anchor["sites"][KB]["wind"]
    result = {}
    for f in sorted(OUT.glob("shore_" + key + "_*.json")):
        row = read(f.stem)
        result[f.stem.split("_")[-1]] = {
            k: paired(np.asarray(row[k])) for k in ("gate", "old")
        }
    archive = {}
    import json
    from pathlib import Path

    for event2, grid, size, mode in json.loads(
        Path(__file__).with_name("experiments.json").read_bytes()
    )["shore"]:
        if (event2, grid) != (event, scale) or mode == "shore":
            continue
        row = read(f"{mode}_{key}_{size}")
        archive[f"{mode}_{size}"] = {
            k: paired(np.asarray(row[k])) for k in ("gate", "old")
        }
    winner = "side-air-stage" if event == "sandy" else "side-stage"
    save("paired_" + key, {n: archive[f"{winner}_{n}"] for n in result})
    save("details_" + key, archive)


if __name__ == "__main__":
    for event, scale in [("sandy", 5), ("sandy", 8), ("dec", 8), ("jan", 8)]:
        score(event, scale)
