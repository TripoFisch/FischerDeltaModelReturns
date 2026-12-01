"""A documented release traced back from the stations that saw it (#196):
fdmr_py.NetworkParcels and fdmr_runner.backtrace on a network whose answer
is known, and the case script's scoring on it."""

import importlib.util
import json
import math
from pathlib import Path

import pytest

fdmr_py = pytest.importorskip("fdmr_py")

from fdmr_runner import backtrace as bt  # noqa: E402

DAY = 86_400
T0 = 1_800_000_000 - 1_800_000_000 % DAY  # a UTC midnight
LAT = 38.0
KM_LON = 1.0 / (111.32 * math.cos(math.radians(LAT)))  # degrees of longitude per km


def river(tmp_path: Path, days: int = 4, q: float = 100.0, area: float = 200.0) -> tuple[Path, Path]:
    """A river of three 5 km channels running east from an inflow (junction
    10) to the sea (junction 13): `q` m3/s through `area` m2, 0.5 m/s."""
    ids = [10, 11, 12, 13]
    geo = {
        "reach": "test", "dims": 1, "network": True,
        "elements": [{"id": i + 1, "up": ids[i], "down": ids[i + 1], "start_m": 0.0, "end_m": 5000.0} for i in range(3)],
        "nodes": [{"id": n, "lon": -121.5 + 5 * k * KM_LON, "lat": LAT, **({"kind": "stage_boundary"} if n == 13 else {})}
                  for k, n in enumerate(ids)],
        "lines": [[[-121.5 + 5 * i * KM_LON, LAT], [-121.5 + 5 * (i + 1) * KM_LON, LAT]] for i in range(3)],
    }
    g = tmp_path / "test.json"
    g.write_text(json.dumps(geo))
    folder = tmp_path / "test"
    folder.mkdir()
    steps = 96
    for d in range(days):
        t = T0 + d * DAY
        name = f"day{d:02d}"
        fdmr_py.write_field_file(str(folder / f"{name}.fdf"), "test", 1, 3, 1, steps, t, 900, [
            ("flow_up", "m3/s", False, [q] * (3 * steps)),
            ("flow_down", "m3/s", False, [q] * (3 * steps)),
            ("area", "m2", False, [area] * (3 * steps)),
        ])
        fdmr_py.write_field_file(str(folder / f"{name}.nodes.fdf"), "test:nodes", 1, 4, 1, steps, t, 900, [
            ("inflow", "m3/s", False, [q, 0.0, 0.0, 0.0] * steps),
            ("export", "m3/s", False, [0.0] * (4 * steps)),
            ("withdrawal", "m3/s", False, [0.0] * (4 * steps)),
            ("volume", "m3", False, [float("nan")] * (4 * steps)),
        ])
    return g, folder


def test_locate_and_distances_along_the_channels(tmp_path):
    reach = bt.load_reach(*river(tmp_path))
    assert reach.days == ["day00", "day01", "day02", "day03"] and reach.sea == [3]
    c, f, off = bt.locate(reach, -121.5 + 7.5 * KM_LON, LAT + 0.0002)
    assert c == 1 and abs(f - 0.5) < 0.01 and 15 < off < 30
    a = bt.Along(reach, 0, 0.5)
    d = a.of([0, 1, 2, 0], [0.5, 0.5, 0.0, 0.0])
    assert [round(x) for x in d] == [0, 5000, 7500, 2500]


def test_hourly_and_from_curve():
    h = bt.hourly([(1800.0, 0.0), (5400.0, 2.0), (9000.0, 0.0)])
    assert h == [(3600.0, 1.0), (7200.0, 1.0)]
    t = [i * 900.0 for i in range(41)]
    s = [math.exp(-(((x - 18000.0) / 3600.0) ** 2)) for x in t]
    c = bt.from_curve(t, s)
    assert all(a % 3600 == 0 for a, _ in c) and max(c, key=lambda p: p[1])[0] == 18000.0
    assert len(bt.from_curve(t, s, most=3)) == 3 and bt.from_curve(t, [0.0] * 41) == []


def test_a_release_carried_forward_is_found_again_tracing_back(tmp_path):
    # Released at 2.5 km at noon on the first day; the station at 12.5 km
    # sees it about 10 km / 0.5 m/s = 5.6 h later. Traced back from its
    # passage, weighted by it, the water passed the release place at the
    # release time, was near it then, and came in by the river, all of it.
    reach = bt.load_reach(*river(tmp_path))
    rel, station = (0, 0.5), (2, 0.5)
    t_rel = T0 + DAY // 2
    fw = bt.forward(reach, rel, t_rel, t_rel + DAY, 900, {"s": station}, parcels=2000)
    p = bt.passage(fw["t"], fw["share"]["s"])
    assert abs(p["centre"] - t_rel - 20_000) < 1800, p
    from_rel = bt.Along(reach, *rel)
    parts = []
    for k, (t, w) in enumerate(bt.from_curve(fw["t"], fw["share"]["s"])):
        b = bt.back(reach, station, t, t_rel - DAY, 900, from_rel, 400, seed=7 + k, keep=t_rel)
        b["footprint"] = bt.footprint(b["distances_at_keep"], 400)
        parts.append((w, b))
        assert abs(b["in_water"] + sum(b["sources"].values()) - 1.0) < 1e-9  # the mass check
        assert set(b["sources"]) <= {0}  # only the river: the sea is downstream
    w = bt.weighted(parts)
    back = bt.passage(w["t"], w["share"])
    assert abs(back["centre"] - t_rel) < 1800, (back["centre"] - t_rel) / 3600
    assert w["footprint"]["median_m"] < 2500, w["footprint"]
    assert w["sources"][0] > 0.95  # a day before the release, all of it was still up the river


def test_the_case_script_scores_a_known_case(tmp_path):
    # The case's script on the river above, with its own case: released at
    # 2.5 km, seen at 12.5 km when the forward run says. Every bar is met.
    spec = importlib.util.spec_from_file_location(
        "oltmann_1997", Path(__file__).resolve().parents[2] / "tools/validation/backtrace/oltmann_1997.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    reach = bt.load_reach(*river(tmp_path))
    pst = lambda t: mod.stamp(t).replace(" PST", "").replace(" ", "T")  # noqa: E731
    t_rel = T0 + DAY // 2
    case = {"clock": "PST",
            "release": {"place": "up", "lon": -121.5 + 2.5 * KM_LON, "lat": LAT, "time": pst(t_rel)},
            "station": [{"name": "s", "place": "down", "lon": -121.5 + 12.5 * KM_LON, "lat": LAT,
                         "samples": [[pst(t_rel + 18_000), 1.0], [pst(t_rel + 21_600), 2.0], [pst(t_rel + 25_200), 1.0]],
                         "curve": True, "peak": pst(t_rel + 21_600)}]}
    r = mod.score(case, reach, parcels=1000)
    s = r["stations"]["s"]
    assert s["path_m"] == 10_000
    assert abs(s["forward"]["peak_error_h"]) <= 1.0, s["forward"]
    assert s["back"]["at_release_place"]["within_bar"], s["back"]
    assert s["back"]["at_release_time"]["within_bar"], s["back"]
    assert s["round_trip"]["centre_error_h"] is not None and abs(s["round_trip"]["centre_error_h"]) < 0.5
    assert list(s["back"]["sources"]) == ["junction 10"]
