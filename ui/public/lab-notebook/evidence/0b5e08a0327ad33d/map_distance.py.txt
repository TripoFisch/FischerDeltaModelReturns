"""Keep transport coordinates separate from cartographic connector lengths."""

import numpy as np
import shapely as sh

import branch_views as branch
import region_inputs as geo
from read_gate_plot import lock, read, write


def check(source, drawing, limits, extensions, physical):
    left, right = limits
    assert 0 <= left < right <= drawing.length
    positions = sh.line_interpolate_point(drawing, [left, right])
    projected = sh.line_locate_point(source, positions, normalized=True)
    distances = sh.distance(positions, source)
    a, b = extensions
    assert a >= 0 and b >= 0
    natural = drawing.length - a - b
    if natural <= 0.0:
        return {"supported": False, "reason": "nonpositive trimmed extent"}
    trim = np.clip((np.array(limits) - a) / natural, 0.0, 1.0)
    linear = np.array(limits) / drawing.length
    plans = {}
    for k, pair in (("compiled", linear), ("projected", projected), ("trim", trim)):
        l, r = pair
        width = (r - l) * physical
        plans[k] = {
            "fractions": pair.tolist(),
            "transport_m": width,
            "time_at_half_ms_minutes": width / 30.0,
            "normalized_gradient": float(r - l),
        }
        if width > 0:
            # The map on the tracked part remains invertible even when a projected
            # transition hits coordinate 0 or 1 on the native channel.
            along = np.linspace(left, right, 81)
            hydraulic = np.interp(along, (left, right), (l, r))
            restored = np.interp(hydraulic, (l, r), (left, right))
            np.testing.assert_allclose(along, restored, atol=0.001, rtol=0)
    shift = max(abs(trim - projected)) * physical
    conflict = abs(plans["trim"]["transport_m"] - plans["projected"]["transport_m"])
    floor = max(60.0, source.length * 0.02)
    valid = bool(
        min(plans[k]["transport_m"] for k in plans) > 0
        and conflict <= floor
        and shift <= floor
    )
    # Interior ordering matters as well. Disallow jumps backward by over a pixel.
    chain = np.linspace(left, right, max(7, int((right - left) / 3) + 1))
    progress = sh.line_locate_point(source, sh.line_interpolate_point(drawing, chain))
    back = max(0.0, -np.min(np.diff(progress)))
    valid = bool(valid and back < 60)
    return {
        "supported": valid,
        "compiled_m": drawing.length,
        "native_m": source.length,
        "input_m": physical,
        "missing_m": right - left,
        "added_endpoint_m": list(extensions),
        "contact_offsets_m": distances.tolist(),
        "coordinate_check_max_m": shift,
        "width_conflict_m": conflict,
        "largest_reverse_step_m": back,
        "equivalence_tolerance_m": floor,
        "cases": plans,
    }


def synthetic():
    source = sh.LineString([(0.0, 0.0), (120.0, 0.0)])
    rows = {}
    for a, b in ((0.0, 0.0), (120.0, 0.0), (0.0, 60.0), (120.0, 60.0)):
        drawing = sh.LineString([(-a, 0.0), (120.0 + b, 0.0)])
        test = check(source, drawing, (a + 10.0, a + 110.0), (a, b), 120.0)
        assert test["supported"]
        assert abs(test["cases"]["trim"]["transport_m"] - 100.0) < 1.0e-8
        assert abs(test["cases"]["projected"]["transport_m"] - 100.0) < 1.0e-8
        rows[str((a, b))] = test["cases"]["compiled"]["transport_m"]
    return rows


def main():
    ident = lock("chainage")
    data = read("intervals")
    assert data["lock"] == lock("intervals")
    net, raw, proof, verified = geo.network()
    assert proof == read("ownership")["verification"]
    ids, _ = branch.select(net, verified, raw, data)
    report = {"lock": ident, "synthetic": synthetic(), "grids": {}}
    for mesh, table in data["cases"].items():
        record = report["grids"][mesh] = {"bridges": {}, "existing_cuts": {}}
        for key, item in table["channels"].items():
            k = int(key)
            cut = isinstance(item["owner"], dict)
            if not (k in ids or cut):
                continue
            j = item["index"]
            group = record["existing_cuts" if cut else "bridges"]
            if k not in raw:
                group[k] = {"supported": False, "reason": "missing source"}
                continue
            e = net["elements"][j]
            axis = geo.tx(sh.LineString(net["lines"][j]))
            length = e["end_m"] - e["start_m"]
            original = proof["checks"][key]["axis"]
            offsets = original["start_gap_m"], original["end_gap_m"]
            if cut:
                owner = item["owner"]
                pos = owner["at"] * axis.length
                limits = (0.0, pos) if owner["inside"] == "down" else (pos, axis.length)
            else:
                limits = tuple(f["chain_m"] for f in item["exact"])
            group[k] = check(raw[k], axis, limits, offsets, length)
        print(
            mesh,
            {
                k: (
                    v["supported"],
                    round(v.get("cases", {}).get("compiled", {}).get("transport_m", 0)),
                    round(
                        v.get("cases", {}).get("projected", {}).get("transport_m", 0)
                    ),
                )
                for k, v in record["bridges"].items()
            },
        )
    write("chainage", report)


if __name__ == "__main__":
    main()
