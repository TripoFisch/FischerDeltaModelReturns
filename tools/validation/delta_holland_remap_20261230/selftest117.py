"""Check dry cells, geometry, local versus global mass and all paired evidence."""

import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from bench117 import gates
from predecessor import PREFIX
from remap117 import DATES, OLD, PATTERN, move, stock

RENEWED = ("renewed", "short", "fixed")


class Box:
    def __init__(self, water):
        self.net = SimpleNamespace(n=np.ones(2, int), channel_of=np.arange(2))
        self.v = np.array(water, dtype=float)
        self.c = np.array([1.0, 2.0])
        self.vp = np.array([2.0])
        self.cp = np.array([3.0])
        self.cb = [np.array([1.0, 0.0])]
        self.vb = [np.array([2.0, 0.0])]
        self.cn = np.array([1.0])

    def mass(self):
        return float(self.v @ self.c + self.vp @ self.cp + self.cb[0] @ self.vb[0])


def manufactured():
    for v, c, w in [
        ([1], [1], [0]),
        ([1], [1], [-1]),
        ([1], [float("nan")], [1]),
        ([1, 2], [1], [4]),
    ]:
        try:
            stock(*map(np.array, (v, c, w)))
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid transfer accepted")
    source = Box([2, 4])
    target = Box([1, 8])
    record = move(source, target, "local")
    np.testing.assert_array_equal(target.c, [2.0, 1.0])
    assert record["redistributed_kg"] == 0.0
    assert source.mass() == target.mass()
    naive = Box([1, 8])
    control = move(source, naive, "global")
    assert control["redistributed_kg"] > 0.0
    np.testing.assert_allclose(source.mass(), naive.mass())
    naive.net.channel_of = np.array([1, 0])
    try:
        move(source, naive, "local")
    except AssertionError:
        pass
    else:
        raise AssertionError("Reordered grid accepted")


def inspect(folder):
    data = json.loads((folder / "results.json").read_bytes())
    summary = json.loads((folder / "summary.json").read_bytes())
    prior = json.loads(OLD.read_bytes())
    assert tuple(data) == tuple(DATES)
    recomputed = json.loads(json.dumps(gates(data, RENEWED), allow_nan=False))
    assert recomputed == summary
    assert (
        summary["three_dates"]["count"] == 17745
        and summary["november"]["count"] == 12383
    )
    n = 0
    for day, row in data.items():
        entries = row["ledger"]
        for site, s in row["sites"].items():
            assert s["observations"] == prior[day]["sites"][site]["observations"]
        for key, value in entries.items():
            if key in ("paired", "cycle"):
                assert value == prior[day]["ledger"][key]
                continue
            n += 1
            assert (
                value["water"] == entries["paired"]["water"]
                and value["water"]["water_pass"]
            )
            p = value["conditioning"]
            b = value["closure"]
            assert (
                p["relative_join_error"] < 1.0e-10
                and max(p["relative_error"], b["relative_error"]) < 1.0e-7
            )
            assert abs(p["suspended_kg"] - b["mass_start"] / 1000.0) < 1.0e-5
            assert abs(b["absolute_final_bed_kg"] - b["bed_kg"] - p["bed_kg"]) < 1.0e-6
            if key != "global":
                assert p["largest_change_kg"] < 1.0e-6
            if key in PATTERN:
                assert p["fields"] == entries["cycle"]["conditioning"]["fields"]
            else:
                assert (
                    p["predecessor"] == PREFIX[day]
                    and p["end"]
                    == entries["local"]["conditioning"]["start"]
                    < p["issue"]
                )
                if key in ("matched", "fixed", "short"):
                    assert p["end"] - p["start"] == 149 * 3600
            if key in RENEWED:
                u = p["updates"]
                assert u["latest"] <= u["cutoff"] == p["end"]
                assert u == entries["renewed"]["conditioning"]["updates"]
                for v in u["inlets"].values():
                    assert (
                        v["ticks"]
                        == v["observed_or_interpolated"] + v["unchanged_gaps"]
                    )
        if day in PREFIX:
            assert (
                entries["fixed"]["conditioning"]["first_mg_l"]
                == entries["matched"]["conditioning"]["first_mg_l"]
            )
            assert (
                entries["fixed"]["conditioning"]["forcing"]
                == entries["short"]["conditioning"]["forcing"]
            )
            assert (
                entries["history"]["conditioning"]["first_mg_l"]
                == entries["renewed"]["conditioning"]["first_mg_l"]
            )
    assert n == 16
    print(n, "new transport replays, six controls and all common-clock scores pass")


if __name__ == "__main__":
    manufactured()
    if len(sys.argv) < 2:
        inspect(Path(__file__).parent)
