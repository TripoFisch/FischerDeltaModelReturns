"""Intentionally contaminated counterfactual, only after all scores were frozen."""

import numpy as np
from fdmr_plugins.river_routing import fields

from sv_lock import complete
from sv_measure import STARTS
from sv_routes import archive, fit, routes
from sv_sources import save


def assess():
    complete()
    older = archive(2023)
    # The 2025 boundary is exclusive. No station data later than 2024 exist.
    later = archive(2025)
    rows = []
    for key, (gs, c, method) in routes().items():
        if method != fields.POWER_LAW:
            continue
        a, sa, why_a = fit(gs, c, method, older, 2023)
        b, sb, why_b = fit(gs, c, method, later, 2023)
        for g in gs:
            name = g.site
            note = {
                "reach": key,
                "station": name,
                "field": g.place_site,
                "earlier_source": sa.get(name),
                "later_source": sb.get(name),
                "earlier_failure": why_a,
                "later_failure": why_b,
                "added": sum(m.t >= STARTS[2023] for m in later.get(g.place_site, [])),
            }
            rows.append(note)
            if not sa.get(name) == sb.get(name) == name:
                continue
            q = np.array(
                [
                    m.flow
                    for m in older[g.place_site]
                    if m.flow > 0 and m.width and m.area
                ]
            )
            quartiles = np.quantile(q, [0.25, 0.5, 0.75])
            a0, w0 = a[name].area(quartiles), a[name].width(quartiles)
            a1, w1 = b[name].area(quartiles), b[name].width(quartiles)
            note.update(
                m3_s=quartiles.tolist(),
                area_pct=(100 * (a1 / a0 - 1)).tolist(),
                width_pct=(100 * (w1 / w0 - 1)).tolist(),
                depth_pct=(100 * ((a1 / w1) / (a0 / w0) - 1)).tolist(),
                velocity_pct=(100 * (a0 / a1 - 1)).tolist(),
            )
    return rows


if __name__ == "__main__":
    rows = assess()
    by_site = {}
    for row in rows:
        if "m3_s" not in row:
            continue
        key = row["field"]
        values = {
            k: row[k] for k in ("area_pct", "width_pct", "depth_pct", "velocity_pct")
        }
        assert key not in by_site or by_site[key] == values
        by_site[key] = values
    summary = {}
    if by_site:
        for key in next(iter(by_site.values())):
            magnitudes = np.abs(np.array([v[key] for v in by_site.values()]))
            largest = magnitudes.max(axis=1)
            summary[key] = {
                "median_abs_pct": np.median(magnitudes),
                "max_abs_pct": magnitudes.max(),
                "sites_over5": int((largest > 5).sum()),
                "sites_over10": int((largest > 10).sum()),
                "largest_at": list(by_site)[int(largest.argmax())],
            }
    save("risk", {"rows": rows, "sites": len(by_site), "summary": summary})
    print(len(rows), len(by_site), summary)
