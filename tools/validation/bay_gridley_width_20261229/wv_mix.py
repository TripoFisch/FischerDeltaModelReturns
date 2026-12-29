"""Follow-up on local spectral endpoints, missing pixels and similar releases."""

import numpy as np
from scipy import ndimage as ndi

from wv_cal import estimate
from wv_common import check, put, read
from wv_eval import interpret, same, score
from wv_obs import raw, regions
from wv_shape import layers, river
from wv_tiles import selected

ZONES = ("main", "stem", "lobe")


def endpoints(data, valid, layer):
    channels = np.stack([data["green"], data["nir"]], axis=-1).astype(float)
    x = channels[layer & valid]
    if len(x) < 50:
        return None, None
    return np.median(x, axis=0), float((x[:, 1] <= 1).mean())


def mapping():
    _, dist, reference = river()
    masks = regions(dist)
    wet = ndi.distance_transform_edt(reference) > 2.0
    dry = (dist > 35.0) & masks["main"]
    ret = {}
    for item in selected():
        v, _ = raw(item)
        masks_raw, good, scl = layers(v)
        wi, near = endpoints(v, good, wet)
        di, _ = endpoints(v, good, dry)
        z = {}
        for zone in ZONES:
            keep = masks[zone]
            denom = keep.sum()
            active = keep & good
            avail = active.sum()
            cloud = (keep & np.isin(scl, (8, 9, 10))).sum()
            label = (active & masks_raw["green"]).sum()
            row = {
                "pixels": denom,
                "available": avail,
                "cloud": cloud,
                "unclassified": (keep & (scl == 7)).sum(),
                "contrast_bounds_m2": [label * 100, (label + denom - avail) * 100],
            }
            if (
                avail >= 0.9 * denom
                and wi is not None
                and di is not None
                and di[1] > wi[1]
            ):
                sample = np.column_stack([v["green"][active], v["nir"][active]]).astype(
                    float
                )
                for name, index in (("two", slice(None)), ("near_ir", slice(1, 2))):
                    unit = (di - wi)[index]
                    values = (di[index] - sample[:, index]) @ unit / (unit @ unit)
                    row[name] = {
                        "area_m2": 100 * denom * np.clip(values, 0.0, 1.0).mean(),
                        "outside": ((values < 0) | (values > 1)).sum(),
                    }
            z[zone] = row
        ret[item["id"]] = {
            "wet": wi.tolist() if wi is not None else None,
            "dry": di.tolist() if di is not None else None,
            "floor": near,
            "metadata_cloud_pct": item["cloud"],
            "zones": z,
        }
    return ret


def clouds():
    dates = []
    for item in selected():
        if item["timestamp"][:10] not in ("2026-06-22", "2026-06-27"):
            continue
        data, _ = raw(item)
        signals, good, _ = layers(data)
        dates.append((signals["green"], good))
    _, d, _ = river()
    result = {}
    for key, m in regions(d).items():
        joint = m & dates[0][1] & dates[1][1]
        result[key] = {
            "total": m.sum(),
            "overlap": joint.sum(),
            "visible_water": [(s & joint).sum() for s, _ in dates],
        }
    return result


def records(zone, method, clock, extra):
    captured = read("pixels")["spatial"]
    times = read("timing")
    rows = []
    for item in selected():
        k = item["id"]
        level = times[k][clock]
        a = (
            extra[k]["zones"][zone].get(method, {}).get("area_m2")
            if method in ("two", "near_ir")
            else captured[k]["metrics"][zone][method]["normal"]
        )
        q = {n: h for n, h in level.items() if n.startswith(("total_", "branch_"))}
        rows.append(
            {"id": k, "group": item["group"], "stage": level["stage"], "area": a, **q}
        )
    return rows


def transfer(rows):
    fit = estimate(rows)
    scores = score(rows, fit)
    matched = same(rows, 0.05, "total_3")
    return {
        "calibration": fit,
        "scores": scores,
        "matched": matched,
        "passes": fit.get("support", False)
        and matched["distinct_controls"] >= 2
        and matched["disputed_days"] >= 2
        and interpret(scores),
    }


def cross(rows, source, shift, tolerance, july=False):
    key = f"{source}_{shift}"
    q = []
    for row in rows:
        if row["group"] == "calibration":
            q.append(dict(row, group="before"))
        elif july and row["group"] == "after" and "_202607" in row["id"]:
            q.append(dict(row, group="disputed"))
        elif not july and row["group"] == "disputed":
            q.append(row)
    z = same(q, tolerance, key)
    delta = [r["area_diff_m2"] for r in z["pairs"]]
    return {
        "dates": z["disputed_days"],
        "controls": z["distinct_controls"],
        "area_delta_m2": np.median(delta) if delta else None,
        "pairs": z["pairs"],
    }


def evaluate():
    check()
    extra = mapping()
    put("cloud", {"scenes": extra, "June_22_27": clouds()})
    match = {}
    fitted = {}
    for clock in ("fixed", "civil"):
        for zone in ZONES:
            for method in ("green", "classified", "two", "near_ir"):
                key = clock + "_" + zone + "_" + method
                rows = records(zone, method, clock, extra)
                fitted[key] = transfer(rows)
                match[key] = {
                    f"{source}_{lag}_{pct}": cross(rows, source, lag, pct / 100)
                    for source in ("total", "branch")
                    for lag in (1, 3, 6)
                    for pct in (5, 10)
                }
                match[key]["july"] = cross(rows, "total", 3, 0.05, True)
    put("fraction", fitted)
    put("alternate", match)


if __name__ == "__main__":
    evaluate()
