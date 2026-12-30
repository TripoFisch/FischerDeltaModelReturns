"""Surveyed low-channel support as an alternative input to visible connectivity."""

import numpy as np
from scipy.ndimage import distance_transform_edt
from archives import BASE, digest, read, emit
from capacity import components
from compartments import monotone, scalar, inside
from series import training
from shapes import fit_cut
from spatial import survey
from banks216 import majority, score
from activation216 import upscale
from fringe_core import reach
from geometry216 import masks


def line_fit(omit):
    field = [
        r
        for d, r in components()[0].items()
        if d[:4] < "2020" and d[:4] != omit and r["positive"] and not r["spill"]
    ]
    assert field and all(r["main"]["width"] > 0 for r in field)
    return monotone([r["stage"] for r in field], [r["main"]["width"] for r in field])


def channels():
    scene = survey()
    channel = scene["channel"]
    _, mask = masks()
    out = {}
    for shift in (-1, 0, 1):
        line = np.roll(channel, shift, axis=1)
        if shift == 1:
            line[:, 0] = False
        if shift == -1:
            line[:, -1] = False
        line &= ~scene["barrier"]
        out[shift] = dict(
            line=line, distance=10.0 * distance_transform_edt(~line), area=mask["area"]
        )
    return out


def choices(stage, discharge, curve, scene, direction):
    output = {}
    active = inside(curve, stage) and discharge > 0.0
    line = direction["line"]
    radius = scalar(curve, stage) / 2
    wide = (direction["distance"] <= radius + 5.0) & ~scene["barrier"]
    if not active:
        wide &= False
    output["width"] = wide
    output["line"] = line & active
    output["polygon"] = wide & direction["area"]
    output["link"] = wide
    assert all(not np.any(v & scene["barrier"]) for v in output.values())
    return output


def contact(proposal, water, core, order, base, band=None, label="contact"):
    fine = upscale(core)
    wanted = np.where(fine, upscale(proposal), water)
    if band is not None:
        wanted = wanted | band
    reached = reach(wanted, order, base["barrier"])
    if label == "link":
        reached &= np.where(fine, upscale(proposal), water)
    use = fine if label in ("contact", "link") else fine | band
    return majority(np.where(use, reached, water))


def tests(model, h, q, channel, width, regularized):
    site = survey()
    z = site["z"]
    core = site["core"]
    boundary = z < h
    mask = model["network"]["shelf"].solve(*model["surface"].costs(h), regularized)
    variants = {"nominal": contact(mask, boundary, core, site["channel"], site)}
    for shift, info in channel.items():
        for name, band in choices(h, q, width, site, info).items():
            if not band.any():
                candidate = variants["nominal"]
            else:
                candidate = contact(
                    mask, boundary, core, info["line"], site, band, name
                )
            variants[f"{name}_{shift}"] = candidate
    return variants


def run():
    previous = read(BASE / "continuity.json")
    data = training()
    mapset = channels()
    out = dict(
        reference=digest(BASE / "continuity.json"), controls={}, total={}, passing=[]
    )
    for year in sorted(set(k[:4] for k in data)):
        ref = {k: r for k, r in data.items() if k[:4] != year}
        model = fit_cut(ref, year)
        width = line_fit(year)
        for day, row in data.items():
            if not day.startswith(year):
                continue
            h, q = row["stage"], row["discharge"]
            eligible = inside(width, h) and q > 0
            summary = out["controls"][day] = dict(
                q=q,
                h=h,
                supported=eligible,
                trial_width=scalar(width, h) if eligible else None,
                tests={},
            )
            for delta in (0.0, -0.12, 0.12):
                for weight in (0.0, 0.5) if delta == 0 else (0.5,):
                    key = f"{delta}_{weight}"
                    offers = tests(model, h + delta, q, mapset, width, weight)
                    entry = summary["tests"][key] = {}
                    for sensor in ("qa", "spectral"):
                        if sensor not in row:
                            continue
                        errors = entry[sensor] = {
                            k: score(*row[sensor], a)[4] for k, a in offers.items()
                        }
                        if delta == 0.0:
                            method = f"shelf{int(weight * 100)}_contact"
                            assert errors["nominal"] == sum(
                                previous["cases"][day]["scores"][sensor][method]
                            )
    for axis in ("low", "high", "all"):
        subset = [
            r
            for r in out["controls"].values()
            if axis == "all"
            or (axis == "low" and r["q"] < 50.0)
            or (axis == "high" and r["q"] > 100.0)
        ]
        totals = out["total"][axis] = {}
        for k, views in subset[0]["tests"].items():
            totals[k] = {
                op: {
                    case: sum(
                        r["tests"][k][op][case] for r in subset if op in r["tests"][k]
                    )
                    for case in views["qa"]
                }
                for op in ("qa", "spectral")
            }
    for kind in ("width", "line", "polygon", "link"):
        approved = True
        for group, values in out["total"].items():
            for tests_by_sensor in values.values():
                for scores in tests_by_sensor.values():
                    for pos in (-1, 0, 1):
                        diff = scores[f"{kind}_{pos}"] - scores["nominal"]
                        approved &= diff <= 0 if group == "high" else diff < 0
        if approved:
            out["passing"].append(kind)
    return out


if __name__ == "__main__":
    value = run()
    print(
        "passed",
        value["passing"],
        "supported",
        sum(r["supported"] for r in value["controls"].values()),
    )
    for axis, rows in value["total"].items():
        for source, v in rows["0.0_0.5"].items():
            print(
                axis,
                source,
                {k: r for k, r in v.items() if k == "nominal" or k.endswith("_0")},
            )
    emit(value, "anchor")
