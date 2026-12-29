"""Can the existing nearest-contact scheme accommodate both genuine openings?"""

from itertools import combinations

import numpy as np
import shapely as sh

import branch_views as bv
import face_routes as faces
import region_inputs as geo
from read_gate_plot import lock, read, write


def ports(grid, net, state, table, index):
    pos = grid["points"]
    m = grid["grid"]
    xy = np.column_stack((m.x, m.y))
    boundary = geo.mesh.boundary_edges(m.tri)
    tree = sh.STRtree(sh.polygons(pos[m.tri]))
    records = {}
    for j, (key, e) in enumerate(index.items()):
        route = geo.tx(sh.LineString(net["lines"][e]))
        tag = []
        for end, event in enumerate(table["channels"][key]["exact"]):
            origin = np.array(event["utm_m"])
            face, _ = faces.nearest_face(state, origin)
            if face is None:
                tag.append({"face": None})
                continue
            i, k = boundary[face]
            here = np.where((m.tri == i).any(1) & (m.tri == k).any(1))[0]
            assert len(here) == 1
            middle = pos[[i, k]].mean(0)
            direction = pos[m.tri[here[0]]].mean(0) - middle
            axis = route.interpolate(event["chain_m"] + (-1 if end == 0 else 1))
            sites = {
                "axis": axis,
                "face": sh.Point(middle + direction / np.linalg.norm(direction)),
            }
            options = {}
            for method, point in sites.items():
                matched = tree.query(point, predicate="within")
                dist = np.linalg.norm(np.array(point.coords[0]) - origin)
                summary = {
                    "triangles": len(matched),
                    "move_m": dist,
                    "supported": False,
                }
                if len(matched) == 1:
                    tri = m.tri[matched[0]]
                    basis = np.vstack((pos[tri].T, np.ones(3)))
                    w = np.linalg.solve(basis, [*point.coords[0], 1.0])
                    assert min(w) > 0 and abs(sum(w) - 1) < 1.0e-10
                    x, y = np.round(w @ xy[tri], 1)
                    # Round the launch exactly as in the stored join and check again.
                    rounded = np.linalg.solve(
                        np.vstack((xy[tri].T, np.ones(3))), [x, y, 1.0]
                    )
                    residual = np.linalg.norm(rounded @ pos[tri] - origin)
                    summary.update(
                        x=x,
                        y=y,
                        rounded_move_m=residual,
                        supported=bool(min(rounded) > 0 and residual <= 25.0),
                    )
                options[method] = summary
            tag.append(
                {
                    "face": face,
                    "element": len(net["elements"]) + 2 * j + end,
                    "end": end,
                    "launch": options,
                }
            )
        records[key] = tag
    return records


def fractions(state, old, centers, elements, faces_used, targets):
    # For any fixed pair of points the difference of squared distances along
    # a face is affine. Checking both ends of each *old* owner interval is exact.
    loc = {e: i for i, e in enumerate(elements)}
    bounds = {}
    for k in faces_used:
        if k in old:
            bounds[k] = old[k]["parts"]
        elif k in targets:
            bounds[k] = [(0.0, 1.0, targets[k])]
        else:
            return "unrequested"
    for i, pieces in bounds.items():
        a, b = state["ends"][i]
        for u, v, e in pieces:
            points = a + np.array([u, v])[:, None] * (b - a)
            distances = np.linalg.norm(points[:, None] - centers, axis=2) ** 2
            if (distances[:, loc[e]] - distances.min(1) > 1.0e-6).any():
                return "return_old" if i in old else "return_new"
    for k in targets:
        a, b = state["ends"][k]
        assert all(
            elements[j] == targets[k] for _, _, j in faces.envelope(a, b, centers)
        )
    return None


def test(grid, state, old, idx, group, options, method):
    added = []
    targets = {}
    failures = []
    for k in group:
        for site in options[k]:
            slot = site["face"]
            if slot is None:
                return {"failure": "locked"}
            if slot in old or slot in targets:
                return {"failure": "duplicate"}
            end = site["end"]
            pt = site["launch"][method]
            if not pt["supported"]:
                return {"failure": "move_or_containment"}
            item = {
                "element": site["element"],
                "x": pt["x"],
                "y": pt["y"],
                "inside": "up" if end == 0 else "down",
                "at": float(end),
            }
            added.append(item)
            targets[slot] = item["element"]
    # A list of distinct interface-adapter elements, each with an endpoint cut.
    join = {**grid["spec"], "cuts": [*grid["spec"]["cuts"], *added]}
    edges = geo.bay.add_cut_edges(
        grid["grid"],
        grid["base"],
        join,
        geo.CFG.get("join", {}).get("cut_edges_m", 400.0),
    )
    current = {idx[tuple(sorted(e))] for e in edges["delta"]}
    all_faces = set(old) | set(targets)
    if not all_faces.isdisjoint(state["locked"]):
        return {"failure": "locked"}
    posts = geo.bay.crossings(join)
    xy = np.array([[r["x"], r["y"]] for r in posts])
    elements = [r["element"] for r in posts]
    assert len(set(elements)) == len(elements)
    # Forcing must remain at the midpoint of the assigned edge.
    for j in sorted(all_faces):
        expected = old[j]["midpoint"] if j in old else targets[j]
        mp = state["ends"][j].mean(0)
        who = np.linalg.norm(xy - mp, axis=1).argmin()
        if elements[who] != expected:
            failures.append("midpoint_old" if j in old else "midpoint_new")
    if not failures:
        issue = fractions(state, old, xy, elements, all_faces, targets)
        if issue:
            failures.append(issue)
    return {
        "failure": failures[0] if failures else None,
        "supplement_matches": current == all_faces,
        "added": len(targets),
    }


def main():
    identity = lock("launch")
    report = read("bridge")
    assert report["lock"] == lock("bridge")
    table = read("intervals")
    chain = read("chainage")
    assert chain["lock"] == lock("chainage") and table["lock"] == lock("intervals")
    idx = report["chosen"]
    required = set(map(str, report["reciprocal_across_meshes"]))
    net, _raw, v, _verified = geo.network()
    assert v == read("ownership")["verification"]
    summary = {"lock": identity, "meshes": {}, "supported": {}}
    groups = {
        ",".join(g): g
        for n in range(1, len(idx) + 1)
        for g in combinations(sorted(idx), n)
    }
    for name in geo.CASES:
        grid = geo.joint(name, net)
        state = faces.boundary(grid)
        old = bv.claims(grid["serialized"]["edges"], grid["spec"], state)
        options = ports(grid, net, state, table["cases"][name], idx)
        edge_index = {v: i for i, v in enumerate(state["edges"])}
        trials = {}
        for key, candidates in groups.items():
            per = trials[key] = {}
            for how in ("axis", "face"):
                result = test(grid, state, old, edge_index, candidates, options, how)
                if not all(
                    chain["grids"][name]["bridges"][s]["supported"] for s in candidates
                ):
                    result["failure"] = "chainage"
                per[how] = result
        summary["meshes"][name] = {"placements": options, "trials": trials}
    for how in ("axis", "face"):
        for strict in (True, False):
            passers = []
            for key, group in groups.items():
                result = [row["trials"][key][how] for row in summary["meshes"].values()]
                if all(
                    not z["failure"] and (not strict or z["supplement_matches"])
                    for z in result
                ):
                    restored = {
                        name: sum(
                            lines["channels"][i]["current"]["missing_wet"]
                            for i in group
                        )
                        for name, lines in table["cases"].items()
                    }
                    passers.append(
                        {
                            "set": key,
                            "restored_m": restored,
                            "preserved": required <= set(group),
                        }
                    )
            eligible = [g for g in passers if g["preserved"]]
            best = max(
                eligible, key=lambda a: min(a["restored_m"].values()), default=None
            )
            summary["supported"][how + ("_native" if strict else "_forced")] = {
                "best": best,
                "passes": passers,
            }
            print(how, strict, len(passers), best)
    write("launch", summary)


if __name__ == "__main__":
    main()
