"""Use two child views of a parent crossing the shoreline twice.
Never changes a hydraulic input or active network. Re-run the runner geometry
and test it against the exact serialized mesh and pre-existing joins.
"""

from copy import deepcopy

import numpy as np
import shapely as sh
from shapely.ops import substring

import face_routes as faces
import line_runs as intervals
import region_inputs as geo
from read_gate_plot import lock, read, write


def select(net, verified, raw, study):
    indices = {}
    reject = {}
    for j, element in enumerate(net["elements"]):
        k = element["id"]
        records = [row["channels"].get(str(k)) for row in study["cases"].values()]
        if not any(
            r and r["owner"] == "bay" and r["current"]["missing_wet"] > 0.0
            for r in records
        ):
            continue
        reasons = []
        if k not in verified or k not in raw:
            reasons.append("missing verification")
        nodes = {element["up"], element["down"]}
        if any(g["node"] in nodes or g.get("channel") == k for g in net["gates"]):
            reasons.append("gate endpoint")
        if any(nodes.intersection(p["nodes"]) for p in net["pools"]):
            reasons.append("pool endpoint")
        for r in records:
            if not r or r["owner"] != "bay" or not r["simple"] or len(r["exact"]) != 2:
                reasons.append("not one supported gap")
                continue
            loss = r["current"]
            if loss["missing"] < 60:
                reasons.append("short")
            if loss["missing_wet"] < 0.95 * loss["missing"]:
                reasons.append("map")
            if loss.get("missing_near_dwr", 0) < 0.95 * loss["missing"]:
                reasons.append("original line")
            if k in raw and any(
                sh.Point(*p["utm_m"]).distance(raw[k]) > 120 for p in r["exact"]
            ):
                reasons.append("detached from original endpoint")
        if reasons:
            reject[k] = sorted(set(reasons))
        else:
            indices[k] = j
    return indices, reject


def cutset(net, index, report, use, p):
    child = {
        k: (deepcopy(v) if k in ("elements", "lines", "nodes") else v)
        for k, v in net.items()
    }
    newnode = max(n["id"] for n in net["nodes"])
    newelem = max(e["id"] for e in net["elements"])
    plans = {}
    for k in use:
        j = index[k]
        a = child["elements"][j]
        node = newnode + len(plans) + 1
        nid = newelem + len(plans) + 1
        rhs = len(child["lines"])
        old = report["channels"][str(k)]
        total = old["length_m"]
        axis = geo.tx(sh.LineString(child["lines"][j]))
        assert abs(total - axis.length) < 0.001
        u, v = [pair["chain_m"] for pair in old["exact"]]
        mid = u + (v - u) * p
        q = mid / total
        x, y = geo.ORIENT.transform(*axis.interpolate(mid).coords[0])
        child["nodes"].append({"id": node, "lon": x, "lat": y})
        lhs = geo.tx(substring(axis, 0.0, mid), geo.ORIENT)
        tail = geo.tx(substring(axis, mid, total), geo.ORIENT)
        child["lines"][j] = [list(x) for x in lhs.coords]
        child["lines"].append([list(x) for x in tail.coords])
        assert lhs.coords[-1] == tail.coords[0]
        origin = net["elements"][j]
        b = deepcopy(a)
        h = (1 - q) * a["bottom_m"][0] + q * a["bottom_m"][1]
        a["bottom_m"][1] = h
        b["bottom_m"][0] = h
        len_m = a["end_m"] - a["start_m"]
        a.update(down=node, end_m=a["start_m"] + q * len_m)
        b.update(id=nid, up=node, start_m=0.0, end_m=(1.0 - q) * len_m)
        child["elements"].append(b)
        assert a["up"] == origin["up"] and b["down"] == origin["down"]
        assert abs(a["end_m"] - a["start_m"] + b["end_m"] - len_m) < 1.0e-8
        plans[k] = {
            "j": j,
            "right": rhs,
            "mid": q,
            "axis": axis,
            "parent_m": len_m,
            "first": u,
            "second": v,
            "ends": [c["utm_m"] for c in old["exact"]],
        }
    assert all(child[k] is net[k] for k in ("gates", "pools", "exports", "links"))
    return child, plans


def claims(edges, join, state):
    ids = {key: i for i, key in enumerate(state["edges"])}
    targets = geo.bay.crossings(join)
    centers = np.array([[c["x"], c["y"]] for c in targets])
    channels = [c["element"] for c in targets]
    assert len(set(channels)) == len(channels)
    result = {}
    for pair in edges["delta"]:
        i = ids[tuple(sorted(pair))]
        assert i not in result and i not in state["locked"]
        a, b = state["ends"][i]
        nearest = np.linalg.norm((a + b) / 2 - centers, axis=1).argmin()
        fractions = faces.envelope(a, b, centers)
        result[i] = {
            "midpoint": channels[nearest],
            "parts": [(lo, hi, channels[j]) for lo, hi, j in fractions],
        }
    return result


def trial(net, index, report, case, water, use, p):
    child, plans = cutset(net, index, report, use, p)
    join = geo.handoff.network_to_mesh("delta", child, "bay", case["serialized"])
    prior = case["spec"]
    state = faces.boundary(case)
    baseline = claims(case["serialized"]["edges"], prior, state)
    slots = {j for r in plans.values() for j in (r["j"], r["right"])}
    assert join["owned"] == [j for j in prior["owned"] if j not in slots]
    assert [c for c in join["cuts"] if c["element"] not in slots] == prior["cuts"]
    assert join["junctions"] == prior["junctions"]
    new = {c["element"]: c for c in join["cuts"] if c["element"] in slots}
    assert set(new) == slots
    edges = geo.bay.add_cut_edges(
        case["grid"],
        case["base"],
        join,
        geo.CFG.get("join", {}).get("cut_edges_m", 400.0),
    )
    owner = claims(edges, join, state)
    changed = [key for key, v in baseline.items() if owner.get(key) != v]
    recovery = {}
    for k, item in plans.items():
        j, l = item["j"], item["right"]
        assert new[j]["inside"] == "up" and new[l]["inside"] == "down"
        theta = item["mid"]
        x, y = item["first"], item["second"]
        axis = item["axis"]
        total = axis.length
        nominal = (
            np.array([new[j]["at"] * theta, theta + new[l]["at"] * (1 - theta)]) * total
        )
        ports = []
        for e, xy in zip((j, l), item["ends"], strict=True):
            face, center = faces.nearest_face(state, np.array(xy))
            matches = [a for a, m in owner.items() if m["midpoint"] == e]
            inside = np.array([new[e][c] for c in ("x", "y")])
            signed = owner.get(face, {})
            reciprocal = (
                face is not None
                and face in matches
                and all(q == e for _, _, q in signed["parts"])
            )
            old_miss = any(q in baseline for q in matches)
            ports.append(
                {
                    "element": e,
                    "face": face,
                    "owned": matches,
                    "reciprocal": bool(reciprocal),
                    "old_collision": old_miss,
                    "contact_to_launch_m": None
                    if center is None
                    else float(np.linalg.norm(center - inside)),
                }
            )
        truth = [(0.0, x, True), (x, y, False), (y, total, True)]
        errors = {}
        for policy, (left, right) in (("sample", nominal), ("exact", (x, y))):
            assert 0.0 <= left < theta * total < right <= total
            partition = [(0.0, left, True), (left, right, False), (right, total, True)]
            delta, _ = intervals.difference(axis, truth, partition, water)
            errors[policy] = {
                "missing_wet": delta["missing_wet"],
                "overlap_wet": delta["overlap_wet"],
                "fractions": [left / total, right / total],
                "physical_fraction_length_m": item["parent_m"] * (right - left) / total,
            }
        recovery[k] = {
            "ports": ports,
            "eligible": all(q["reciprocal"] and not q["old_collision"] for q in ports),
            "midpoint": theta,
            "parent_length_m": item["parent_m"],
            "rendered_length_m": total,
            "gap_m": y - x,
            "crossings": errors,
        }
    result = {
        "existing_cuts": len(prior["cuts"]),
        "unchanged_old_cuts": True,
        "junctions": len(prior["junctions"]),
        "owned_before": len(prior["owned"]),
        "owned_after": len(join["owned"]),
        "nodes_added": len(child["nodes"]) - len(net["nodes"]),
        "changes_to_existing_faces": changed,
        "rows": recovery,
    }
    for method in ("sample", "exact"):
        summary = {
            k: report["total"]["current"][k] for k in ("missing_wet", "overlap_wet")
        }
        for c, row in recovery.items():
            for label in summary:
                summary[label] += (
                    row["crossings"][method][label]
                    - report["channels"][str(c)]["current"][label]
                )
        result[method] = summary
    return result


def common(table):
    frozen = set.intersection(
        *(
            {k for k, r in v["rows"].items() if r["eligible"]}
            for cases in table.values()
            for v in cases.values()
        )
    )
    return sorted(frozen)


def main():
    ident = lock("bridge")
    report = read("intervals")
    assert report["lock"] == lock("intervals")
    net, raw, proof, verified = geo.network()
    assert proof == read("ownership")["verification"]
    ids, reject = select(net, verified, raw, report)
    print("candidates", ids, flush=True)
    water = geo.bank()
    grids = {k: geo.joint(k, net) for k in geo.CASES}
    answer = {"lock": ident, "chosen": ids, "rejected": reject, "groups": {}}
    use = list(ids)
    # Filter to the same supported set across all three meshes and child origins.
    for strategy in ("all", "reciprocal"):
        table = answer["groups"][strategy] = {}
        for mesh, grid in grids.items():
            cases = report["cases"][mesh]
            table[mesh] = {}
            for name, p in (("half", 0.5), ("first", 1 / 3), ("last", 2 / 3)):
                table[mesh][name] = trial(net, ids, cases, grid, water, use, p)
            print(strategy, mesh, table[mesh]["half"]["exact"], flush=True)
        safe = common(table)
        if strategy == "all":
            use = safe
        elif sorted(use) != safe:
            answer["unstable"] = True
    answer["reciprocal_across_meshes"] = safe
    print("stable", safe)
    write("bridge", answer)


if __name__ == "__main__":
    main()
