"""Check Golden Gate boundary reconstruction and vertical profile reconstruction."""

import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from benicia import WINDOWS, Trial, inputs
from port_chicago import boundary
from stage import interpolate
from strait import Measured, profiles
from support import save, stats


def run(period, geometry, donor):
    b = inputs()
    a, m, e = WINDOWS[period]
    sea = b.c28.fetch_noaa_wl

    def gauge(site, *args):
        raw = sea(site, *args)
        return boundary(raw) if period == "flood" and site == "9414290" else raw

    if geometry == "mapped":
        trial = Measured("all", profiles())
        section = trial.data[23]["section"]
    else:
        trial = Trial(geometry)
        section = b.build_corridor_with_carquinez_trench(geometry != "rect")[0][23]
    trial.ocean_donor = donor
    with patch.object(b.c28, "fetch_noaa_wl", gauge):
        h = b.run_coupled_hydraulics(a, m, e, geometry != "rect", 0.0, experiment=trial)
    start = h["spin"]
    t = h["tg"][start:]
    out = {}
    for sid, points, sigma in zip(
        ("up", "lo"), b.fetch_usgs_benicia_dual_ec(a, e), (b.SIGMA_UP, b.SIGMA_LO)
    ):
        y = interpolate(points, t)
        plain = h["ben_" + sid + "_p1"][start:]
        wtd = []
        fixed = []
        for row in trial.columns[start:]:
            z, s = row if geometry == "mapped" else row[5][:2]

            def read(z0, z=z, s=s):
                return b.psu2ec(
                    b.layered.sample_p1_profile(
                        z, s, z0, section_z=section[0], section_w=section[1]
                    )
                )

            wtd.append(read(z[-1] + sigma * (z[0] - z[-1])))
            if geometry == "mapped":
                fixed.append(read(z[-1] + sigma * 80 * 0.3048))

        def compare(model, y=y):
            return {"all": stats(y, model), "last5": stats(y[-480:], model[-480:])}

        out[sid] = {"plain": compare(plain), "area": compare(wtd)}
        if fixed:
            out[sid]["height"] = compare(fixed)
    out["port"] = stats(interpolate(sea("9415144", a, e), t), h["z_pch_mod"][start:])
    out["lower_peak"] = float(np.max(h["ben_lo_p1"][start:]))
    out["flow_means_m3_s"] = {
        s: float(np.mean(h[s][start:])) for s in ("q_sac", "q_sjr", "qr_sv3", "qj_sv3")
    }
    return out


if __name__ == "__main__":
    for item in sys.argv[1:]:
        period, geo, mode = item.split(":")
        r = run(period, geo, mode == "donor")
        save("bay_" + item.replace(":", "_"), r)
