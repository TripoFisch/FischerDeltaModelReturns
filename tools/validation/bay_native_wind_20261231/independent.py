"""Independent earlier WCOFS and buoy check of the read-time conversion."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np

from fdmr_runner import coast
from fdmr_runner.native import Cycle

from axes import mapping, rotation
from collect_rotation import FIRST
from gfs import HOUR, digest, require
from stations import SITES, snapshot, stats, vectors


def validate(cycle, grid, source, store, out):
    m, g = mapping(Cycle(cycle/"versions/ours"), grid)
    records = json.loads((source/"sources.json").read_bytes())
    boxes = {v["target"]: source/name for name, v in records.items()}
    times = np.array(sorted(boxes))
    np.testing.assert_array_equal(times, FIRST+3*HOUR*np.arange(1, 57))
    max_mesh, max_speed = 0., 0.
    raw = []
    for t in times:
        path = boxes[t]
        receipt = records[path.name]
        require(digest(path.read_bytes()) == receipt["file"], "source modified")
        require(receipt["issue"]+receipt["lead"]*HOUR == t and 3 <= receipt["lead"] <= 24,
                "unexpected lead time")
        with np.load(path) as f:
            pair = np.stack((f["wind_u"], f["wind_v"]), axis=-1)
        raw.append(pair)
        reference = rotation(pair, g.angle)
        speed = np.linalg.norm(reference, axis=-1)-np.linalg.norm(pair, axis=-1)
        max_speed = max(max_speed, float(np.nanmax(abs(speed))))
        test = coast.mesh_box({"ofs": "wcofs"}, g, m, path)
        expected = m.at_nodes(reference.transpose(2, 0, 1)).T
        actual = np.column_stack((test["wind_u"], test["wind_v"]))
        require(np.isfinite(expected).all() and np.isfinite(actual).all(), "missing wet vector")
        max_mesh = max(max_mesh, float(np.max(abs(expected-actual))))
    raw = np.array(raw)
    sites = {}
    with snapshot(store) as db:
        for site in ("46013", "46026"):
            lon, lat, elevation = SITES[site]
            settings = {"ofs": "wcofs", "extension": {"wind": {"lon": lon, "lat": lat}}}
            node = coast.wind_index(settings, g)
            i, j = np.unravel_index(node, g.mask.shape)
            delta = np.hypot((g.lon[i, j]-lon)*np.cos(np.radians(lat)), g.lat[i, j]-lat)*111195.
            require(delta <= 5000., "buoy outside support")
            times2, candidate = coast.held_wind(settings, g, boxes)
            np.testing.assert_array_equal(times, times2)
            angle = g.angle[i, j]
            unchanged = raw[:, i, j]
            np.testing.assert_allclose(candidate, rotation(unchanged, angle), rtol=0., atol=1.e-12)
            double = rotation(candidate, angle)
            sensor = vectors(db, "ndbc", site, times[0], times[-1]+1)
            common = np.array([t in sensor for t in times])
            measured = np.array([[sensor[t]["u"], sensor[t]["v"]] for t in times[common]])
            report = dict(height_m=elevation, distance_m=float(delta), axis_degrees=float(np.degrees(angle)),
                          raw=stats(unchanged[common], measured), earth=stats(candidate[common], measured),
                          double=stats(double[common], measured), missing=times[~common].tolist())
            for mode, a in (("raw", unchanged), ("earth", candidate), ("double", double)):
                report[mode]["by_day"] = {}
                for issue in (FIRST+np.arange(7)*86400):
                    rows = (times[common] > issue) & (times[common] <= issue+86400)
                    day = datetime.fromtimestamp(int(issue), timezone.utc).date().isoformat()
                    report[mode]["by_day"][day] = stats(a[common][rows], measured[rows])
            report["passes"] = (report["earth"]["pairs"] >= 40 and report["earth"]["vector_rmse"] <
                                min(report[key]["vector_rmse"] for key in ("raw", "double")))
            sites[site] = report
    preserved = all(digest(file.read_bytes()) == records[file.name]["file"] for file in boxes.values())
    passed = (all(row["passes"] for row in sites.values()) and preserved and max_speed <= 1.e-6
              and max_mesh <= 2.e-6)
    receipt = dict(sources=digest((source/"sources.json").read_bytes()), unchanged=preserved,
                   times=len(times), stations=sites, max_speed_change_m_s=max_speed,
                   max_mesh_component_error_m_s=max_mesh, passed=passed)
    with out.open("x", encoding="utf8") as f:
        json.dump(receipt, f, indent=2, allow_nan=False, sort_keys=True)
        f.write("\n")
    print("Pass", passed, "maxima", max_mesh, max_speed)
    for key, row in sites.items():
        print(key, row["distance_m"], row["earth"]["pairs"],
              [row[k]["vector_rmse"] for k in ("raw", "earth", "double")])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("cycle", "grid", "source", "store", "out"):
        parser.add_argument(key, type=Path)
    a = parser.parse_args()
    validate(a.cycle, a.grid, a.source, a.store, a.out)
