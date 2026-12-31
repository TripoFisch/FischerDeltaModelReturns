"""Vertical support and scalar covariance, on measured source-grid geometry."""

import numpy as np
from acquire import ensure
from audit import stat


def layers(data, o, s, read, deep, faces, velocity):
    use = o.gate[s.edge]
    e = s.edge[use]
    n = s.nodes[use]
    c = s.cell[use]
    L = s.L[use]
    safety = o.sign[e]
    normal = o.n[e] * safety[:, None]
    a, b = s.a[use], s.b[use]
    depth = data.fine.bed + read.level
    ha = np.sum(depth[n] * a, axis=1)
    hb = np.sum(depth[n] * b, axis=1)
    h = (ha + hb) / 2
    cross = L * h
    u = read.u[:, c] * normal[None, :, 0] + read.v[:, c] * normal[None, :, 1]
    scale = data.sigma[:, None]
    layers = u * cross * scale
    bulk = np.einsum("ij,ij->i", velocity[c], normal)
    volume = bulk * cross
    ensure(np.max(abs(layers.sum(0) - volume)) <= 1e-7, "vertical water disagreement")
    rows = {}
    selected = {"all": o.gate, "shallower": o.gate & ~deep, "deep": deep}
    for index in np.flatnonzero(o.gate):
        selected[f"edge_{index}"] = np.arange(len(o.gate)) == index
    for label, mask in selected.items():
        ix = mask[e]
        signed = float(volume[ix].sum())
        gross = float(abs(layers[:, ix]).sum())
        vertical = float(abs(volume[ix]).sum())
        net_faces = float(abs(faces["direct"][mask]).sum())
        err = abs(signed - float(o.sign[mask] @ faces["direct"][mask]))
        ensure(
            err < 1e-7 and gross >= vertical - 1e-7 and vertical >= net_faces - 1e-7,
            "invalid profile identity",
        )
        top = u[0, ix]
        floor = u[-1, ix]
        opposite = top * floor < 0
        area = cross[ix]
        mask_data = {
            "lead": read.lead,
            "signed": signed,
            "layer_gross": gross,
            "column_gross": vertical,
            "face_gross": net_faces,
            "error": err,
            "opposite_m2": float(area[opposite].sum()),
            "active_opposite_m2": float(
                area[opposite & (abs(top) > 0.1) & (abs(floor) > 0.1)].sum()
            ),
            "support_m2": float(area.sum()),
            "speed_diff_area": float(np.sum(area * (top - floor) ** 2)),
            "mean_m_s": signed / float(area.sum()),
            "surface_m_s": float(np.average(top, weights=area)),
            "bed_m_s": float(np.average(floor, weights=area)),
            "signed_others": {k: float(o.sign[mask] @ v[mask]) for k, v in faces.items()},
        }
        quality = {}
        for key, raw in read.quality.items():
            field = raw[:, n].astype(float)
            ca = np.einsum("ski,ki->sk", field, a)
            cb = np.einsum("ski,ki->sk", field, b)
            moment = h * (ca + cb) * 0.5 + (hb - ha) * (cb - ca) / 12
            full = scale * u * moment * L
            simple = bulk * L * np.sum(scale * moment, axis=0)
            quality[key] = {
                "full": float(full[:, ix].sum()),
                "bulk": float(simple[ix].sum()),
                "top_minus_bottom": float(
                    np.average(
                        0.5 * (ca[0, ix] + cb[0, ix] - ca[-1, ix] - cb[-1, ix]), weights=area
                    )
                ),
            }
        mask_data["quality"] = quality
        rows[label] = mask_data
    return rows


def group(rows):
    def col(k):
        return np.array([r[k] for r in rows])

    amount = float(col("layer_gross").sum())
    area = float(col("support_m2").sum())
    ensure(area > 0 and amount > 1e-6, "negligible aperture")
    quality = {}
    for key in ("salinity", "temperature"):
        selected = [(r["quality"][key], r["layer_gross"]) for r in rows if key in r["quality"]]
        if not selected:
            continue
        true, bulk, water, profile = np.array(
            [(s["full"], s["bulk"], v, s["top_minus_bottom"]) for s, v in selected]
        ).T
        difference = true - bulk
        ensure(np.all(water > 1e-6), "unsupported gross flux")
        quality[key] = {
            "samples": len(selected),
            "full": stat(true),
            "depth_mean": stat(bulk),
            "missed_covariance": stat(difference),
            "flux_error_per_gross": stat(difference / water),
            "top_minus_bottom": stat(profile),
        }
    alternating = col("surface_m_s") * col("bed_m_s") < 0
    comparisons = {}
    for key in rows[0]["signed_others"]:
        alt = np.array([r["signed_others"][key] for r in rows])
        diff = alt - col("signed")
        comparisons[key] = {
            "difference_from_direct_m3_s": stat(diff),
            "reversals": int(np.count_nonzero(alt * col("signed") < 0)),
        }
    return {
        "hours": len(rows),
        "max_signed_error_m3_s": float(col("error").max()),
        "signed_m3_s": stat(col("signed")),
        "gross_m3_s": stat(col("layer_gross")),
        "loss_from_vertical_percent": 100 * float(1 - col("column_gross").sum() / amount),
        "loss_from_horizontal_percent": 100
        * float((col("column_gross").sum() - col("face_gross").sum()) / amount),
        "opposite_area_percent": 100 * float(col("opposite_m2").sum() / area),
        "both_active_opposed_area_percent": 100 * float(col("active_opposite_m2").sum() / area),
        "vertical_velocity_contrast_rms_m_s": float(np.sqrt(col("speed_diff_area").sum() / area)),
        "top_bed_opposed_hours": int(np.count_nonzero(alternating)),
        "quality": quality,
        "remap": comparisons,
    }


def property_report(samples, o, bed, deep):
    details = {k: group([s[k] for s in samples]) for k in samples[0]}
    for idx in np.flatnonzero(o.gate):
        details[f"edge_{idx}"].update(
            length_m=float(o.L[idx]), depth_m=float(bed[idx]), deep=bool(deep[idx])
        )
    return details
