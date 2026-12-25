"""C100C replays. Hold boundary conditions, vertical reconstruction and sensor pairs fixed."""

from __future__ import annotations

import sys
import time

import numpy as np
from support import DATA, experiment, save, stats

WINDOWS = {
    "flood": ("2024-01-28", "2024-02-01", "2024-02-15"),
    "autumn": ("2026-11-19", "2026-11-23", "2026-12-07"),
}


class Trial:
    def __init__(self, case):
        self.case = case
        self.columns = []
        self.flux = []

    def sections(self, cells, faces, beds, widths):
        self.beds = beds
        # The compact trench in C100 stops one cell short of the monitoring location.
        # Retain the original crest in the reference. Test a narrowing only below
        # the sill, leaving the upper widths unchanged.
        if self.case == "narrow":
            for i in range(18, 23):
                z, w, p, dx = cells[i]
                w[1] *= 0.5
                p[1] = w[1] + 8

    def configure(self, block):
        if self.case == "entrain":
            # C149A bottom entrainment only where the canyon is deeper than 16 m.
            block.set_slot_shear_entrainment(0.15, 16.0)
        if self.case in ("form", "sill", "sill_ri", "sharp", "sharp_ri"):
            block.set_geometry_form_drag(True)
        if self.case.startswith("sill"):
            block.set_form_drag_max_width(1400.0)
        if self.case.startswith("sharp"):
            block.set_form_drag_max_width(900.0)
        if self.case.endswith("_ri"):
            block.set_ri_braked_exchange(True)

    def sample(self, k, block):
        z, s, a = block.levels(), block.salinities(), block.areas()
        self.columns.append([(z[i], s[i], a[i]) for i in range(18, 25)])
        self.flux.append(block.flows()[18:25])


def inputs():
    base = experiment(100)
    base.c28.CACHE_DIR = DATA / "cache/c28_agency"
    base.DATASETS_DIR = DATA / "datasets"
    base.C100_BUNDLE = base._load_c100_bundle()
    if not base.C100_BUNDLE:
        raise ValueError("missing USGS bundle")
    return base


def run(window, case):
    start = time.perf_counter()
    dates = WINDOWS[window]
    base = inputs()
    for sid in ("9414290", "9415144"):
        if not (
            base.c28.CACHE_DIR / f"noaa_{sid}_water_level_{dates[0]}_{dates[2]}.json"
        ).exists():
            raise FileNotFoundError(sid)
    trial = Trial(case)
    shear = {"shear": 3.5e-5, "c134": 3.5e-4}.get(case, 0.0)
    h = base.run_coupled_hydraulics(*dates, case != "rect", shear, experiment=trial)
    spin = h["spin"]
    scores = {"window": dates, "case": case}
    for depth, key in (("lo", "lower_19ft"), ("up", "upper_71ft")):
        obs = h["obs"][f"benicia_{key}"]
        mod = h[f"ben_{depth}_p1"]
        scores[depth] = stats(obs[spin:], mod[spin:])
        scores[depth + "_last5"] = stats(obs[-480:], mod[-480:])
        scores[depth + "_p0_last5"] = stats(obs[-480:], h[f"ben_{depth}_p0"][-480:])
        # Nearest deep cell can accommodate the actual mounting heights.
        # This is a location sensitivity, not a replacement for the station.
        height = (19 if depth == "lo" else 71) * 0.3048
        shifted = []
        for row in trial.columns:
            z, s, _ = row[4]
            sample = z[-1] + height
            shifted.append(
                base.psu2ec(base.layered.sample_p1_profile(z, s, sample))
                if sample < z[0]
                else np.nan
            )
        scores[depth + "_adjacent_height"] = stats(obs[spin:], shifted[spin:])
        scores[depth + "_adjacent_height_last5"] = stats(obs[-480:], shifted[-480:])
    if case == "rect" and window == "autumn":
        # No time-aligned 3D data in this snapshot. Preserve only its historical reference.
        base.fetch_noaa_sfbofs = lambda *_: []
        scores["suisun"] = base.run_c100c_port_chicago_suisun_stage(h)
    scores["port_chicago"] = stats(
        h["obs"]["port_chicago_wl"][spin:], h["z_pch_mod"][spin:]
    )
    cols = trial.columns[-480:]
    profiles = {}
    for i in range(7):
        z, s, a = (np.array([r[i][j] for r in cols]) for j in range(3))
        profiles[i + 18] = dict(
            bed=float(z[0, 3]),
            interface=np.mean(z[:, 2]),
            mean_s=s.mean(0),
            section_salinity=np.mean(np.sum(a * s, axis=1) / a.sum(1)),
        )
    scores["late_profiles"] = profiles
    scores["late_flux_m3s"] = np.mean(trial.flux[-480:], axis=0)
    scores["freshwater_m3s"] = {
        key: float(np.mean(h[key][-480:]))
        for key in ("q_sac", "q_sjr", "qr_sv3", "qj_sv3")
    }
    print(
        window,
        case,
        round(time.perf_counter() - start, 1),
        "late lower, lower/upper RMSE and stage",
        *(
            round(scores[k][m], 3)
            for k, m in (
                ("lo_last5", "modeled"),
                ("lo", "rmse"),
                ("up", "rmse"),
                ("port_chicago", "centered"),
            )
        ),
        flush=True,
    )
    return scores


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        window, case = arg.split(":")
        save("benicia_" + window + "_" + case, run(window, case))
