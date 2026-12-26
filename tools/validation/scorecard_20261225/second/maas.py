"""An aligned, branch-free Rhine section test. Preserve C135's original mixing parameters."""

import json
import sys
from itertools import pairwise
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lekhaven import DX, replay
from support import DATA, ROOT, save


def geometry(*, endpoint=None):
    # RWS station descriptions give river kilometres 1030.1 and 1005.2.
    # Anchor the mouth, Lekhaven and Krimpen using station coordinates.
    channels = json.loads((ROOT / "regions/rhine-meuse/tidal.json").read_bytes())[
        "channels"
    ]
    selected = [
        "nieuwe-waterweg-mouth",
        "nieuwe-waterweg",
        "nieuwe-maas-west",
        "nieuwe-maas",
        "nieuwe-maas-east",
    ]
    points = []
    profiles = []
    total = 0
    for name in selected:
        ch = next(r for r in channels if r["id"] == name)
        xy = np.array(ch["coords"])
        scale = np.array([111195 * np.cos(np.radians(51.92)), 111195])
        t = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0) * scale, axis=1))]
        points.extend(zip(total + t, xy))
        profiles.extend(
            (total + s["at_m"] * t[-1] / ch["length_m"], s) for s in ch["sections"]
        )
        total += t[-1]

    def loc(name):
        d = json.loads((DATA / "more" / ("lek_oct_" + name + ".json")).read_bytes())[
            "WaarnemingenLijst"
        ][0]["Locatie"]
        return np.array([d["Lon"], d["Lat"]])

    def project(pt):
        choices = []
        for (a, x), (b, y) in pairwise(points):
            if b <= a:
                continue
            v = (y - x) * scale
            w = (pt - x) * scale
            f = np.clip(w @ v / (v @ v), 0, 1)
            choices.append((np.linalg.norm(w - f * v), a + f * (b - a)))
        return min(choices)[1]

    start = project(loc("hoekvanholland_z"))
    ref = project(loc("rotterdam.lekhaven_Cl"))
    tail = np.linalg.norm((points[-1][1] - loc("krimpenaandelek.lek_z")) * scale)
    if endpoint:
        total = project(loc(endpoint+"_z"))
        if total <= ref:
            raise ValueError("boundary is downstream of the dock")
        tail = 0
    length = 24900.0 + total - ref + tail
    dx = length / round(length / DX)
    mapped = []
    for mid in np.arange(dx / 2, length, dx):
        x = np.interp(mid, [0, 24900, length], [start, ref, total + tail])
        _, p = min(profiles, key=lambda k: abs(k[0] - x))
        mapped.append((p["z"], p["w"], p["p"], dx))
    return mapped, int(24900 / dx)


def main():
    cells, i = geometry()
    print(len(cells), i, cells[0][-1], flush=True)
    for tag in sys.argv[1:]:
        out = {}
        for period in ("oct", "pia", "autumn"):
            mapped = tag in ("mapped", "braked", "mapped_river")
            site = i if mapped else 33 if tag == "relocated" else 29
            r = replay(
                period,
                tag != "mapped_river",
                True,
                corridor=cells if mapped else None,
                braked=tag == "braked",
                site=site,
            )
            out[period] = dict(r, index=site)
            print(
                tag,
                period,
                [round(v.get("rmse", -1)) for v in r["scores"].values()],
                round(r["mean_upstream_input_m3s"]),
                flush=True,
            )
        save("maas_" + tag, out)


if __name__ == "__main__":
    main()
