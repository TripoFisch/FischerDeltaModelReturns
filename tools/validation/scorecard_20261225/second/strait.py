"""Read elevations across the local channel normal, independent of the EC records."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from benicia import WINDOWS, Trial, inputs
from support import DATA, ROOT, save, stats

sys.path.insert(0, str(ROOT / "tools"))
from seabed import Built

# Stations at roughly one 2-km cell spacing on the navigation channel.
# The bridge transect is centered on the monitored pier. Compute the local
# normal from adjacent sections, avoiding a longitude-only slice on bends.
LINE = np.array(
    [
        [-122.230, 38.061],
        [-122.208, 38.059],
        [-122.188, 38.055],
        [-122.176, 38.046],
        [-122.159, 38.031],
        [-122.140, 38.034],
        [-122.1266, 38.0449],
        [-122.107, 38.046],
        [-122.085, 38.051],
        [-122.065, 38.058],
        [-122.043, 38.061],
        [-122.020, 38.060],
        [-121.998, 38.067],
    ]
)
SCALE = np.array([111195 * np.cos(np.radians(38.045)), 111195.0])


def profiles():
    dem = Built(DATA / "survey.pmtiles")
    out = {}
    for i in range(1, len(LINE) - 1):
        dx, dy = (LINE[i + 1] - LINE[i - 1]) * SCALE
        normal = np.array([-dy, dx]) / np.hypot(dx, dy)
        # Same nominal 2.4 km width cap as C100 to avoid including the lateral basins twice.
        across = np.arange(-1197.5, 1200.0, 5.0)
        a, b = (LINE[i] + across[:, None] * normal / SCALE).T
        elev = np.array([dem.at(x, y, 16) for x, y in zip(a, b)]) - 0.969
        # Retain the connected channel. Zero-coded land pixels have NaN elevation.
        valid = np.isfinite(elev)
        if not valid[len(elev) // 2]:
            raise ValueError("dry channel center")
        left = np.where((~valid) & (across < 0), across, -1200.0).max()
        right = np.where((~valid) & (across > 0), across, 1200.0).min()
        wet = (left < across) & (across < right)
        heights = elev[wet]
        bed = heights.min()
        z = np.r_[bed, np.arange(np.ceil(bed + 0.1), 1), 6.0]
        w = np.array([(heights < k).sum() * 5.0 for k in z])
        p = np.r_[0, np.cumsum(np.hypot(np.diff(w), 2 * np.diff(z)))]
        out[17 + i] = {
            "point": LINE[i],
            "bed": bed,
            "width": w[-1],
            "area_m2": np.maximum(0.0, -heights).sum() * 5,
            "cross_m": across[wet],
            "bed_m": heights,
            "section": [z.tolist(), w.tolist(), p.tolist(), 2000.0],
        }
    return out


class Measured(Trial):
    def __init__(self, case, sections):
        super().__init__(case)
        self.data = sections

    def sections(self, cells, faces, beds, widths):
        for i, record in self.data.items():
            if self.case == "bridge" and i != 23:
                continue
            cells[i] = tuple(record["section"])
            beds[i] = record["bed"]
            widths[i] = record["width"]

    def configure(self, block):
        if self.case == "drag":
            block.set_geometry_form_drag(True)
        if self.case == "sill":
            block.set_geometry_form_drag(True)
            block.set_form_drag_max_width(1400.0)

    def sample(self, k, block):
        z, s = block.levels()[23], block.salinities()[23]
        self.columns.append((z, s))


def run(period, case, d):
    base = inputs()
    trial = Measured(case, d)
    h = base.run_coupled_hydraulics(*WINDOWS[period], True, 0.0, experiment=trial)
    spin = h["spin"]
    result = {"port": stats(h["obs"]["port_chicago_wl"][spin:], h["z_pch_mod"][spin:])}
    for key, label, height in [
        ("lo", "lower_19ft", 19 * 0.3048),
        ("up", "upper_71ft", 71 * 0.3048),
    ]:
        obs = h["obs"]["benicia_" + label][spin:]
        result[key + "_sigma"] = stats(obs, h["ben_" + key + "_p1"][spin:])
        for desc, bed in [
            ("section", d[23]["bed"]),
            ("local", float(np.min(d[23]["bed_m"][abs(d[23]["cross_m"]) < 180]))),
        ]:
            z0 = bed + height
            pred = np.array(
                [
                    base.psu2ec(base.layered.sample_p1_profile(z, s, z0))
                    if z[-1] <= z0 <= z[0]
                    else np.nan
                    for z, s in trial.columns[spin:]
                ]
            )
            result[key + "_" + desc] = dict(
                stats(obs, pred), level=z0, last5=stats(obs[-480:], pred[-480:])
            )
    print(
        period,
        case,
        str([(k, v.get("n"), round(v.get("rmse", 0))) for k, v in result.items()]),
        flush=True,
    )
    return result


if __name__ == "__main__":
    d = profiles()
    if not sys.argv[1:]:
        save("transects", d)
        print([(i, round(v["bed"], 1), v["width"]) for i, v in d.items()])
    for arg in sys.argv[1:]:
        period, case = arg.split(":")
        save("strait_" + period + "_" + case, run(period, case, d))
