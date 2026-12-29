"""Validate approach geometry before running the unchanged trial conditions."""

from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import literal
import regional
from mouth_grid import LAB, array, freeze, read, save


def driver():
    src = literal.corrected(Path("regional.rs").read_text())
    key = "first > 0. && first < 15."
    assert src.count(key) == 1
    return src.replace(key, "first > 0. && first < 300.")


def approaches():
    data = read("interfaces")["meshes"]["original"]
    z = array("interface_original", data["private"])
    xy = np.column_stack((np.round(z["x"], 1), np.round(z["y"], 1)))
    out = {}
    for k, row in data["routes"].items():
        sections = [p["stored"]["section"] for p in row["ends"]]
        for j, p in enumerate(row["ends"]):
            side = p["stored"]
            a, b = xy[side["nodes"]]
            speed = 0.25 * min(sections) / sections[j]
            velocity = np.asarray(side["normal"]) * speed
            t, s = np.linalg.solve(np.column_stack((velocity, a - b)), a - p["point"])
            assert 0 < s < 1 and 0 < t < 300
            err = abs(t - side["setback"] / speed)
            assert err < 1e-6
            out[f"{k}_{j}"] = {"speed": speed, "seconds": t, "edge_fraction": s, "error": err}
    return out


def main():
    identity = freeze("setback")
    freeze("literal")
    source = driver()
    check = approaches()
    original = regional.run

    def run(params):
        with TemporaryDirectory(dir=LAB) as tmp, chdir(tmp):
            Path("regional.rs").write_text(source)
            return original(params)

    with patch.object(regional, "run", run):
        regional.main()
    save("setback", {"identity": identity, "sides": check})


if __name__ == "__main__":
    main()
