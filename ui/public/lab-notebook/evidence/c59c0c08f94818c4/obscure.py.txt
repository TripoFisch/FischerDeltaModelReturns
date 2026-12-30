"""Selective masking and vegetation on the same ordinary-channel footprint."""

import numpy as np
from scipy.ndimage import distance_transform_edt, binary_dilation
from inputs import HERE, digest, emit
from pixels import cases, window, calibration, fine
from red import choices
from channel_grid import Placement
from measure import counts, combine


def run():
    records = cases("first")
    place = Placement()
    near = place.hydro > 0.5
    domain = place.scene.masks["lower"]
    ring = distance_transform_edt(~near) <= 2.0
    shapes = dict(
        channel=near & domain, bank=ring & ~near & domain, other=~ring & domain
    )
    assert sum(int(a.sum()) for a in shapes.values()) == domain.sum()
    rows = {}
    for day, item in choices():
        row = records[day]
        clear, water = row["labels"]["green_nir"]
        scl = fine(window(item, "SCL")[0])
        cal, _ = calibration(item)
        red, metadata = window(item, "B04")
        values = (red.astype(float) + cal["offset"]) / cal["scale"]
        p = row["bands"]
        g, n, s = (p[k] for k in ("B03", "B08", "B11"))
        index_valid = (
            clear & (values >= 0) & (values <= 1) & (red > 0) & (n + values > 0)
        )
        index = (n - values) / np.where(n + values > 0, n + values, 1.0)
        candidate = np.isin(scl, [2, 7]) & binary_dilation(clear)
        for k, x in p.items():
            raw = window(item, k)[0]
            if k == "B11":
                raw = fine(raw)
            candidate &= (x >= 0.0) & (x <= 1.0) & (raw > 0.0)
        candidate &= (g + n > 0) & (g + s > 0)
        extra = clear | candidate
        masks = place.models(day, row)[0]
        summary = rows[day] = dict(red=metadata, areas={}, errors={})
        for key, zone in shapes.items():
            valid = clear & zone
            avail = index_valid & zone
            labels = summary["areas"][key] = dict(
                size=int(zone.sum()),
                clear=int(valid.sum()),
                rejected=int((~clear & zone).sum()),
                lift=int((candidate & zone).sum()),
                classes=np.bincount(scl[zone], minlength=12).astype(int).tolist(),
                paired=int(avail.sum()),
                vegetation=int((avail & (index > 0.3)).sum()),
                index=float(np.median(index[avail])) if avail.any() else None,
                reflectance=[
                    float(np.median(u[avail])) if avail.any() else None
                    for u in [g, n, s, values]
                ],
                assigned=int((masks["stage"] & zone).sum()),
            )
            for attr, alternative in [("nir", g > n), ("swir", g > s)]:
                labels[attr] = int((valid & alternative).sum())
                labels[attr + "_added"] = int((zone & candidate & alternative).sum())
            labels["disagree"] = int((valid & ((g > n) != (g > s))).sum())
        for use, v in [("normal", clear), ("sensitivity", extra)]:
            for attr, alternative in [("nir", g > n), ("swir", g > s)]:
                summary["errors"][use + "_" + attr] = {
                    k: counts(v & domain, alternative, masks[k])
                    for k in ("stage", "reference", "contact", "static")
                }
    totals = {}
    for name, zone in shapes.items():
        subset = [v["areas"][name] for v in rows.values()]
        z = totals[name] = {
            k: sum(v[k] for v in subset)
            for k in (
                "size",
                "clear",
                "rejected",
                "assigned",
                "paired",
                "vegetation",
                "lift",
                "nir",
                "swir",
                "nir_added",
                "swir_added",
                "disagree",
            )
        }
        z["classes"] = np.sum([v["classes"] for v in subset], axis=0).tolist()
        z["median_ndvi"] = float(
            np.median([v["index"] for v in subset if v["index"] is not None])
        )
        z["excess_after_unseen_wet"] = {
            key: z["assigned"] - z["rejected"] - z[key] for key in ("nir", "swir")
        }
        flood = [
            counts(
                zone & r["labels"]["green_nir"][0],
                r["labels"]["green_nir"][1],
                np.zeros_like(zone),
            )
            for r in records.values()
            if r["discharge"] > 500.0
        ]
        z["broad"] = combine(flood)["counts"][:2]
    errors = {
        op: {arm: combine(r["errors"][op][arm] for r in rows.values()) for arm in spec}
        for op, spec in next(iter(rows.values()))["errors"].items()
    }
    return dict(
        input=digest(HERE / "first-images.json"),
        areas=totals,
        counts=errors,
        days=rows,
        columns=["clear", "wet", "false_wet", "missed"],
        reflectance=["green", "near_ir", "shortwave_ir", "red"],
    )


if __name__ == "__main__":
    out = run()
    print(out["areas"])
    print(
        {op: {k: v["wrong"] for k, v in r.items()} for op, r in out["counts"].items()}
    )
    emit(out, "obscuration")
