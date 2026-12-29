"""The 1956 tide with and without a simulated Chipps closure.

Sources are identified in sausalito.md. Input speeds are already reported
in prototype-equivalent ft/s. They are physical model readings, not data
from instruments in the Bay. Neither a field RMSE nor an operating limit.
"""

import json
from region_review import csv_rows
from sherman import save, HERE

# Station, case-mean speed pairs (base, barrier), table differences.
# Section 4.2.2 independently describes the direction and distance ordering.
PAIRS = {
    "R": ((2.6, 0.1, -2.5), (3.3, 0.1, -3.2)),
    "J": ((2.0, 1.2, -0.8), (3.1, 1.7, -1.4)),
    "I": ((3.8, 3.7, -0.1), (3.5, 3.5, 0.0)),
}


def audit():
    # Table 7.8. Check dimensions instead of applying the scale twice.
    H, V = 1000, 100
    speed = V**0.5
    scale_time = H / speed
    assert scale_time == 100 and H * V * speed == 1e6
    assert (24 * 60 + 50) / scale_time == 14.9
    rows = []
    for band, j in enumerate(("flood", "ebb")):
        bounds = []
        for name, record in PAIRS.items():
            base, closed, delta = record[band]
            assert abs(closed - base - delta) < 1e-9
            a, b = (closed - 0.05) / (base + 0.05), (closed + 0.05) / (base - 0.05)
            bounds.append((a, b))
            rows.append(
                dict(
                    site=name,
                    phase=j,
                    open_m_s=0.3048 * base,
                    closed_m_s=0.3048 * closed,
                    retained=closed / base,
                    min_fraction=a,
                    max_fraction=b,
                )
            )
        assert all(a[1] < b[0] for a, b in zip(bounds, bounds[1:]))
    csv_rows("sausalito-response", rows)
    # The archived study families share modern forcing and topology metadata.
    cases = {}
    for c in ("aug19", "sep03", "oct03", "oct18", "nov02", "nov19"):
        current = json.loads((HERE / (c + "-current-check.json")).read_bytes())
        survey = json.loads((HERE / (c + "-admittance-net.json")).read_bytes())
        sites = [v["site"] for v in current.values()]
        assert len(sites) == 4
        cases[c] = dict(
            issue=current["106"]["origin"],
            gauges=sites,
            exterior=survey["boundary"],
            historical_tide=False,
            paired_barrier=False,
        )
    save(
        "sausalito-controls.json",
        dict(
            storage_scale=H**2 * V,
            velocity_scale=speed,
            discharge_scale=H * V * speed,
            time_scale=scale_time,
            modern=cases,
        ),
    )


if __name__ == "__main__":
    audit()
