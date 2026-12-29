"""Measure open support across the lake and compare it to the model width."""

from habitat import XY, ROOT, D, SCENES, observe, terrain, np, json, rasterio
from sherman import save
from coupled import package, history, breach, fixed_ports, SCR
from resistance_hypothesis import area_at
from unittest.mock import patch
from fdmr_plugins.tidal_network import _section_at


def profile():
    receipt = json.loads((ROOT / "scenes.json").read_text())
    tr = rasterio.Affine(*receipt["selected"][SCENES[0]]["transform"][:6])
    views = [observe(n, receipt) for n in SCENES]
    valid = views[0][0] & views[1][0]
    z = terrain(valid.shape, tr)
    m = {k: valid & views[0][1][k] & views[1][1][k] for k in views[0][1]}
    # North bank to the southern end of the shallow water, stations 0.003 degrees apart.
    # The same center longitude is used at each transect to avoid maximizing width.
    out = {}
    for lat in [38.052, 38.049, 38.046, 38.043, 38.040]:
        x, y = (~tr) * XY.transform(-121.795, lat)
        i, j = int(y), int(x)
        info = out[str(lat)] = {}
        for key, mask in m.items():
            a = b = j
            if mask[i, j]:
                while mask[i, a - 1]:
                    a -= 1
                b += 1
                while mask[i, b]:
                    b += 1
            row = z[i, a:b]
            info[key] = dict(
                width_m=(b - a) * 10,
                median_z_m=float(np.nanmedian(row)) if len(row) else None,
                below_zero_m=int((row < 0).sum() * 10),
            )
        print(lat, [(k, v["width_m"], v["median_z_m"]) for k, v in info.items()])
    return out


class Surveyed(Exception):
    pass


def inspect(net, h, arm):
    result = {}
    for number in (281, 282, 297, 299, 301):
        i = net.channel_ids.index(number)
        _, _, l, r, p = net.channels[i]
        sections = [p[0], net.midpoints[i][0], p[1]]
        levels = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 2.5])
        weights = np.array([0.25, 0.5, 0.25])
        volume = weights @ np.array([area_at(s, levels) for s in sections]) * l
        width = weights @ np.array([_section_at(s, levels)[0] for s in sections])
        result[number] = dict(
            length_m=l,
            level_m=levels.tolist(),
            volume_m3=volume.tolist(),
            width_m=width.tolist(),
        )
        print(number, "width", width.round(1), "volume", volume.round())
    save("widths.json", dict(sections=result, transects=profile()))
    raise Surveyed()


if __name__ == "__main__":
    try:
        with (
            patch.object(breach, "HERE", SCR),
            patch.object(breach, "frozen", history),
            patch.object(fixed_ports, "apply", inspect),
        ):
            breach.run(package("aug19"), "aug19", "survey", lambda *_: 0)
    except Surveyed:
        pass
