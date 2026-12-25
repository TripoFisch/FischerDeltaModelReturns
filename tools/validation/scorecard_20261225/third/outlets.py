"""Align every ADCP transect to the stage measured during its field visit."""

import json
from collections import defaultdict
from unittest.mock import patch

import mississippi as m
import numpy as np
from support import DATA, save, stamp, stats


def early(src, sid, q, start, end, unit):
    if sid in m.RIVERS:
        raw = json.loads((DATA / "third" / ("early" + sid + ".json")).read_bytes())
        pts = [
            (stamp(x["time"]), float(x["value"]) * 0.028316846592, None)
            for x in (f["properties"] for f in raw["features"])
            if x["value"] and x["unit_of_measure"] == "ft^3/s"
        ]
    else:
        raw = json.loads((DATA / "third" / ("msl" + sid + ".json")).read_bytes())
        offset = {
            "8760922": 0.14,
            "8761724": 0.12,
            "8761927": 0.13,
            "8764227": 0.15,
            "8761305": 0.14,
        }[sid]
        pts = [
            (stamp(x["t"]), float(x["v"]) + offset, None) for x in raw["data"] if x["v"]
        ]
    return sorted(r for r in pts if start <= r[0] < end)


def profiles(site):
    stages = {
        x["field_visit_id"]: float(x["value"]) * 0.3048
        for x in (
            f["properties"]
            for f in json.loads(
                (DATA / "third" / ("gauge" + site + ".json")).read_bytes()
            )["features"]
        )
        if x["reading_type"] == "MeanGageHeight"
        and x["parameter_code"] == "00065"
        and x["unit_of_measure"] == "ft"
        and x["value"]
        and x["approval_status"] == "Approved"
    }
    visits = defaultdict(list)
    for f in json.loads((DATA / "more" / ("section" + site + ".json")).read_bytes())[
        "features"
    ]:
        x = f["properties"]
        key = x["field_visit_id"]
        if not (
            x["channel_measurement_type"] == "adcp"
            and "2015" <= x["time"] < "2026"
            and key in stages
            and x["channel_area"]
            and x["channel_width"]
        ):
            continue
        if x["channel_area_unit"] != "ft^2" or x["channel_width_unit"] != "ft":
            raise ValueError(site)
        w = float(x["channel_width"]) * 0.3048
        if w > 0:
            visits[key].append(
                [
                    int(x["time"][:4]),
                    stages[key],
                    w,
                    float(x["channel_area"]) * 0.3048**2 / w,
                ]
            )
    years, h, width, depth = np.array([np.median(v, axis=0) for v in visits.values()]).T
    training = years < 2022

    # Use hydraulic depth at a common +1 m relative to the local staff.
    # This removes stage variation without inferring a geodetic offset.
    def estimate(k):
        return {
            "depth_m": float(np.median(depth[k] - h[k] + 1.0)),
            "width_m": float(np.median(width[k])),
        }

    check = ~training
    pred = estimate(training)["depth_m"] + h[check] - 1.0
    return {
        "visits": len(years),
        "pre2022": int(training.sum()),
        "early": estimate(training),
        "all": estimate(np.ones_like(training)),
        "test_corrected": stats(depth[check], pred),
        "test_static": stats(
            depth[check], np.full_like(pred, np.median(depth[training]))
        ),
    }


def main():
    p = {s: profiles(s) for s in m.RIVERS[-2:]}
    out = {"profiles": p}
    original = m.records
    for label, start, end in [
        ("earlier", stamp("2026-12-03"), stamp("2026-12-10")),
        ("later", m.START, m.END),
    ]:
        r = out[label] = {}
        with patch.object(m, "records", early if label == "earlier" else original):
            for case in ("base", "pooled", "early", "all"):
                if case in ("early", "all"):
                    with patch.object(
                        m, "sections", lambda site, case=case: p[site][case]
                    ):
                        y = m.network(8, True, start, end)
                else:
                    y = m.network(8, case == "pooled", start, end)
                r[case] = y
                print(
                    label,
                    case,
                    [round(y[s]["rmse"]) for s in m.RIVERS[-2:]],
                    flush=True,
                )
    save("outlets", out)


if __name__ == "__main__":
    main()
