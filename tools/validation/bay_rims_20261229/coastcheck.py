"""Overlay partial footprints in true colour. No water-depth conversion."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import rasterio
import shapely
from rasterio.features import geometry_mask
from scipy.ndimage import distance_transform_edt

from airborne import CREDIT, DATA, GRID, PANELS
from channels import split
from history import digest, domain, frozen, read, save, water
from outlines import outline, project
from simplify import active_mesh

CUT = (-0.1, 0.0, 0.1)


def regions():
    seed = project(shapely.Point(-122.427, 37.915))
    bounds = project(shapely.box(-123.12, 37.35, -121.83, 38.28)).intersection(
        shapely.box(544200, 4100000, 620000, 4300000)
    )
    authority = split(water().intersection(bounds), seed)
    mesh = split(
        outline(active_mesh("full")[0], domain()[0])[0].intersection(bounds), seed
    )
    a = authority["main"].difference(mesh["main"]).difference(mesh["separate"])
    b = mesh["main"].difference(authority["main"]).difference(authority["separate"])
    return {"outside_main": a, "main_dry": b}, mesh, authority, bounds


def count(pixels, valid, p):
    sample = p[pixels & valid]
    return {
        "pixels": int(pixels.sum()),
        "valid": len(sample),
        "median": float(np.median(sample)) if len(sample) else None,
        "fraction": [float(np.mean(sample > t)) for t in CUT] if len(sample) else [],
    }


def panel(name, info, manifest, masks):
    entries, model, shore, extent = masks
    key, no = PANELS[name]
    target = sorted(shapely.get_parts(entries[key]), key=lambda g: -g.area)[no]
    assert abs(target.area - info["source"]["area_m2"]) < 0.01
    dates = manifest[name + "_index"]
    receipt = manifest[name + "_tile"]
    result = {
        "source_days": dates.get("dates"),
        "date_complete": dates["usable"],
        "eligible": False,
    }
    if not receipt["usable"]:
        return result
    path = DATA / receipt["name"]
    assert path.parent == DATA and receipt["sha256"] == digest(path)
    with rasterio.open(path) as f:
        assert f.crs.to_epsg() == GRID and f.count == 4 and f.width == f.height == 1200
        assert np.allclose(tuple(f.bounds), info["bounds"], rtol=0.0, atol=0.05)
        assert np.allclose(f.res, (3.0, 3.0), rtol=0.0, atol=0.0001)
        a = f.read()
        grid = f.transform
        valid = (f.dataset_mask() > 0) & (a.max(axis=0) > 0)
    ratio = np.sum(valid) / valid.size
    spread = a[:, valid].std(axis=1)
    assert ratio > 0.95 and spread.min() > 1.0
    result.update(valid_fraction=ratio, spread=spread.tolist(), pixel_m=3.0)

    def pixel(area):
        return geometry_mask([area], out_shape=valid.shape, transform=grid, invert=True)

    m = pixel(model["main"])
    s = pixel(shore["main"])
    d = pixel(target)
    elsewhere = pixel(model["separate"]) | pixel(shore["separate"])
    base = pixel(extent) & ~elsewhere
    near = np.zeros_like(base)
    for field in (m, s):
        near |= (distance_transform_edt(field) + distance_transform_edt(~field)) <= 5.0
    g, n = a[[1, 3]].astype(float)
    p = (g - n) / np.maximum(1.0, g + n)
    valid &= (g + n) > 0.0
    strengths = []
    supported = []
    groups = {}
    for mode, mask in (("whole", base), ("interior", base & ~near)):
        numbers = {
            label: count(mask & field, valid, p)
            for label, field in (("wet", m & s), ("dry", ~m & ~s), ("conflict", d))
        }
        ok = min(row["valid"] for row in numbers.values()) >= 500
        if ok:
            wet, dry, test = (
                np.array(numbers[q]["fraction"]) for q in ("wet", "dry", "conflict")
            )
            ok = wet[1] - dry[1] >= 0.15
            strengths.extend((abs(dry - test) - abs(wet - test)).tolist())
        groups[mode] = numbers
        supported.append(bool(ok))
    result.update(
        groups=groups,
        eligible=all(supported) and dates["usable"],
        wet_advantage=strengths,
    )
    if result["eligible"]:
        result["proximity"] = (
            "wet"
            if min(strengths) > 0
            else "dry"
            if max(strengths) < 0
            else "ambiguous"
        )
    fig, axs = plt.subplots(1, 2, figsize=(13.6, 7.8))
    rgb = a[:3].transpose(1, 2, 0)
    for ax in axs:
        ax.imshow(rgb, origin="upper")
        ax.set_axis_off()
    axs[0].set_title("Aerial view   ·   3.6 km across   ·   north up")
    axs[1].set_title("Blue model   ·   yellow map   ·   pink study patch")
    for field, color, lw in (
        (m, "#36bff5", 0.85),
        (s, "#f5ef35", 0.85),
        (d, "#ff5abe", 1.3),
    ):
        axs[1].contour(field.astype(float), levels=[0.5], colors=[color], linewidths=lw)
    fig.suptitle(name + "   ·   " + str(result["source_days"]), fontsize=15)
    fig.text(0.5, 0.035, CREDIT, ha="center", fontsize=9)
    fig.tight_layout(rect=(0.012, 0.03, 0.988, 0.98))
    file = DATA / ("check-" + name + ".png")
    assert not file.exists()
    fig.savefig(file, dpi=105)
    plt.close(fig)
    result.update(private_view=file.name, sha256=digest(file))
    return result


def main():
    assert not Path("aerial.json").exists()
    plan = read("tiles.json")
    archive = read("flights.json")
    assert plan["lock"] == frozen("air") and archive["lock"] == frozen("request")
    masks = regions()
    findings = {}
    for name in PANELS:
        try:
            r = panel(name, plan["views"][name], archive["files"], masks)
        except (AssertionError, rasterio.errors.RasterioError) as exc:
            r = {"eligible": False, "failure": type(exc).__name__}
        findings[name] = r
        print(
            name,
            r.get("eligible"),
            r.get("proximity"),
            r.get("source_days"),
            flush=True,
        )
    save("aerial", {"lock": frozen("analysis"), "cutoffs": CUT, "cases": findings})


if __name__ == "__main__":
    main()
