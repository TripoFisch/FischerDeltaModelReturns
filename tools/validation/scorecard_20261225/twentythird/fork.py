"""Build effective sections without moving a station or prescribing the split."""

import json
import subprocess
from copy import deepcopy

import numpy as np
from sections import REGION
from support import ROOT

CONTROL = "df09266a1ccb3446376b99c8c26592de22f81e5c"
BASIN = "atch-basin-cyp"
FAN = "wax-to-bay"


def original():
    name = (REGION / "tidal.json").relative_to(ROOT).as_posix()
    return json.loads(
        subprocess.check_output(["git", "show", f"{CONTROL}:{name}"], cwd=ROOT)
    )


def length_m():
    path = json.loads((REGION / "tidal_paths.json").read_bytes())["lines"][BASIN]
    lon, lat = np.radians(path).T
    h = (
        np.sin(np.diff(lat) / 2) ** 2
        + np.cos(lat[:-1]) * np.cos(lat[1:]) * np.sin(np.diff(lon) / 2) ** 2
    )
    return round(float(12_742_000 * np.arcsin(np.sqrt(h)).sum()), 1)


def side_channels(sec, span, bed):
    # A bank slopes up over half a metre, then has vertical sides.
    # Resolve the transition and the common water levels in 10 cm increments.
    z = np.unique(np.r_[sec["z"], np.round(np.arange(bed, 3.01, 0.1), 3)])
    depth = np.maximum(z - bed, 0)
    side = span * np.minimum(depth / 0.5, 1)
    main = np.interp(z, sec["z"], sec["w"])
    p = np.interp(z, sec["z"], sec["p"])

    def area(w):
        return np.r_[0, np.cumsum((w[1:] + w[:-1]) * np.diff(z) * 0.5)]

    a, b = area(main), area(side)
    # With common Manning n, K*n = sum(A_i * R_i^(2/3)). Solve for the
    # equivalent wetted perimeter so new shallows do not drag on the core.
    wet = b > 0
    k = a * (a / p) ** (2 / 3)
    k[wet] += b[wet] * (b[wet] / (side[wet] + 2 * depth[wet])) ** (2 / 3)
    total = a + b
    p[wet] = total[wet] * (total[wet] / k[wet]) ** 1.5
    width = main + side
    sec.update(
        z=z.tolist(),
        w=np.round(width, 3).tolist(),
        p=np.round(p, 3).tolist(),
        banks_m=[-float(width[-1]) / 2, float(width[-1]) / 2],
    )
    if not all(np.all(np.diff(sec[key]) > 0) for key in ("z", "w", "p")):
        raise ValueError("non-monotone section")
    if not np.all(np.diff(total * (total / sec["p"]) ** (2 / 3)) > 0):
        raise ValueError("non-monotone conveyance")


def build(base, span=2600, bed=-1, shorten=True):
    net = deepcopy(base)
    by_name = {c["id"]: c for c in net["channels"]}
    if shorten:
        c = by_name[BASIN]
        c["section_vintage"] = dict(
            from_utc="2024-01-01T00:00:00Z",
            length_m=c["length_m"],
            length_basis=c["length_basis"],
            earlier=deepcopy(c["sections"]),
        )
        c["length_m"] = length_m()
        c["length_basis"] = "effective hydraulic length from mapped open-water path"
        for i, s in enumerate(c["sections"]):
            s["at_m"] = round(c["length_m"] * i / (len(c["sections"]) - 1), 3)
    if span:
        for i, sec in enumerate(by_name[FAN]["sections"][6:], 1):
            side_channels(sec, span * min(i / 2, 1), bed)
    return net


if __name__ == "__main__":
    print("Mapped length", length_m())
    (REGION / "tidal.json").write_text(
        json.dumps(build(original()), separators=(",", ":"), ensure_ascii=False) + "\n",
        encoding="utf8",
        newline="\n",
    )
