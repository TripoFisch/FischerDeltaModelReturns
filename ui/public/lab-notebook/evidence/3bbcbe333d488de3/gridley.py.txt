"""Contrast registered gauge locations and paired discharge errors. No fitting."""

import hashlib
import json
import math
import sys
from pathlib import Path

import tomllib
from fdmr_runner import ledger, overlays
from fdmr_runner.region import load_region
from shapely.geometry import LineString, Point

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "regions/sf-bay-delta"


def geometry(folder):
    cfg = tomllib.loads((CFG / "region.toml").read_text("utf8"))
    cycle = json.loads((folder / "index.json").read_bytes())
    out = {"cycle": cycle["cycle"], "locations": {}}
    for site, station in (
        ("11370500", "KWK"),
        ("11377100", "BND"),
        ("THA", None),
        ("GRL", "GRL"),
        ("FSB", None),
    ):
        gauge = next(g for g in cfg["gauges"] if g["site"] == site)
        key = gauge["reach"]
        r = next(r for r in cycle["reaches"] if r["id"] == key)
        shape = json.loads((folder / (key + ".json")).read_bytes())
        axis = json.loads((CFG / (key + ".json")).read_bytes())
        x = 0 if gauge["role"] == "release" else axis["gauges_m"][site]
        k = next(
            i for i, e in enumerate(shape["elements"]) if e["start_m"] <= x < e["end_m"]
        )
        pt = (
            next(s for s in cfg["stations"] if s["site"] == station)
            if station
            else gauge
        )

        def local(coords, pt=pt):
            return (
                (coords[0] - pt["lon"]) * 111195 * math.cos(math.radians(pt["lat"])),
                (coords[1] - pt["lat"]) * 111195,
            )

        lines = [LineString(list(map(local, line))) for line in shape["lines"]]
        origin = Point(0, 0)
        best = min(range(len(lines)), key=lambda i: lines[i].distance(origin))

        if site == "GRL":
            grl = next(g for g in load_region(CFG).gauges if g.site == site)
            sampled = ledger._station_element(grl, overlays.load(CFG), shape)
            assert sampled == best and sampled != k
            out["future_discharge_check_element"] = sampled
            stages = tomllib.loads((CFG / "flood_stages.toml").read_text("utf8"))
            ref = next(
                i
                for group in stages.values()
                if isinstance(group, list)
                for i in group
                if isinstance(i, dict) and i.get("id") == grl.forecast["point"]
            )
            out["forecast_point_to_grl_m"] = round(
                math.hypot(*local([ref["lon"], ref["lat"]])), 1
            )

        def at(i, s, lines=lines, shape=shape):
            element = shape["elements"][i]
            assert lines[i].length > 0
            return element["start_m"] + (element["end_m"] - element["start_m"]) * s

        chosen = lines[k].interpolate(
            (x - at(k, 0)) / (at(k, 1) - at(k, 0)), normalized=True
        )
        proj = at(best, lines[best].project(origin, normalized=True))
        out["locations"][site] = {
            "role": gauge["role"],
            "flow_element": k,
            "flow_chain_m": x,
            "comparison": (
                "temperature location " + station if station else "configured gauge"
            ),
            "comparison_nearest_element": best,
            "projected_chain_m": round(proj, 1),
            "registration_distance_m": round(chosen.distance(origin), 1),
            "distance_to_assigned_element_m": round(lines[k].distance(origin), 1),
            "distance_to_any_element_m": round(lines[best].distance(origin), 1),
            "example_forcing_only": [
                a["how"] for a in r["assumptions"] if site in a["input"].split()
            ],
        }
    return out


def compare():
    raw = (HERE.parent / "field_outlook_20261227/shared.json").read_bytes()
    assert (
        hashlib.sha256(raw).hexdigest()
        == json.loads((HERE / "receipts.json").read_bytes())["sha256"][
            "field_outlook_20261227/shared.json"
        ]
    )
    rows = json.loads(raw)["complete"]["sf-bay-delta"]
    output = {}
    for site in ("GRL", "FSB", "11377100"):
        result = []
        for row in sorted(rows, key=lambda a: a[0]):
            if row[1] != "hold" or row[4] != site or row[5] != "discharge":
                continue
            assert row[6:8] == ["flow", "m3/s"]
            issues = row[15]
            assert len({it[0] for it in issues}) == len(issues) == 10

            def pooled(which, skip=None, issues=issues):
                sub = [it for it in issues if it[0] != skip]
                return math.sqrt(
                    sum(it[1] * it[which] ** 2 for it in sub) / sum(it[1] for it in sub)
                )

            assert all(
                math.isclose(pooled(i), row[9 + i], abs_tol=1e-6) for i in (2, 3)
            )
            gaps = [pooled(2, it[0]) - pooled(3, it[0]) for it in issues]
            result.append(
                {
                    "day": row[0],
                    "pairs": row[8],
                    "model": round(row[11], 4),
                    "hold": round(row[12], 4),
                    "signed_p10_p90": [round(a, 4) for a in row[13:15]],
                    "better": sum(it[2] < it[3] for it in issues),
                    "worse": sum(it[2] > it[3] for it in issues),
                    "drop_one_start_model_minus_hold_range": [
                        round(min(gaps), 4),
                        round(max(gaps), 4),
                    ],
                }
            )
        assert [r["day"] for r in result] == list(range(1, 15))
        output[site] = result
    return output


if __name__ == "__main__":
    print(
        json.dumps(
            {"geometry_only": geometry(Path(sys.argv[1])), "issued_m3_s": compare()},
            indent=2,
        )
    )
