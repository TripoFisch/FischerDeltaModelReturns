"""Later simulated tides. The first day alone was used for design."""

from unittest.mock import patch

import numpy as np

import normal
import split
from depth import EDGES, KINDS, evaluate, evaluate_mesh
from mouth_grid import MESHES, freeze, keep, read, save
from pin import contacts, samples


def later(grid, meta, mode):
    assert mode == "replay"
    selected = np.flatnonzero(
        ((grid.t - grid.t[0]) % 3600 == 0) & ((grid.t - grid.t[0]) > 86400)
    )
    assert selected[0] == 100 and np.all(np.diff(selected) == 4)
    return grid.t[selected], grid.q[selected], grid.cc, grid.join


def cases(z, meta, opt, q, dev):
    xy = np.column_stack((z.x, z.y))
    records = {}
    totals = {
        k: 0
        for k in (
            "raw",
            "corrected",
            "strong",
            "strong_raw",
            "strong_corrected",
            "supported",
        )
    }
    hourly = np.zeros((len(q), 2), dtype=int)
    for name, port in contacts(meta).items():
        f = port["mesh"]
        tri = z.tri[f["cell"]]
        (edge,) = np.flatnonzero(np.isin(tri[EDGES], f["nodes"]).all(1))
        point = np.array([f["weights"]])
        before, after, _, _ = evaluate(
            xy[tri], z.depth[tri], opt[:, tri], [int(edge)], "transport", point, False
        )
        s = port["index"]
        cutoff = 0.1 * np.max(abs(dev[:, s]))
        strong = abs(q[:, s]) > cutoff
        active = abs(q[:, s]) > 1.0e-6
        n = np.asarray(f["normal"])
        current = before[:, 0] @ n
        revised = after[:, 0] @ n
        wrong = (current * q[:, s] >= 0) & active
        issue = (revised * q[:, s] >= 0) & active
        hourly += np.column_stack((wrong, issue)).astype(int)
        local = {
            "supported": int(active.sum()),
            "strong": int(strong.sum()),
            "raw": int(wrong.sum()),
            "corrected": int(issue.sum()),
            "strong_raw": int((wrong & strong).sum()),
            "strong_corrected": int((issue & strong).sum()),
        }
        for k, v in local.items():
            totals[k] += v
        examples = np.flatnonzero(issue | wrong)[:3]
        records[name] = {
            "threshold": float(cutoff),
            "counts": local,
            "examples": [
                {
                    "hour_from_first": 25 + int(k),
                    "target_to_bay": float(q[k, s]),
                    "outward_before": float(current[k]),
                    "outward_after": float(revised[k]),
                }
                for k in examples
            ],
        }
    return {
        "contacts": records,
        "totals": totals,
        "hourly_raw_then_corrected": hourly.tolist(),
    }


def main():
    key = freeze("transfer")
    dev = read("normal")
    inventory = read("interfaces")
    assert read("depth")["selected"] == "transport"
    assert all(
        t["solve_0.01"][k]["passes"]
        for t in read("split")["meshes"].values()
        for k in t["solve_0.01"]
    )
    report = {"identity": key, "meshes": {}}
    for name in MESHES:
        meta = inventory["meshes"][name]
        z = normal.model(meta, name)
        _, baseline = samples(z, name, dev)
        with patch.object(normal, "vectorized", later):
            result, arrays = normal.exercise(z, meta, "replay")
        item = report["meshes"][name] = {"original": result}
        if not result["success"]:
            print(name, result["error"])
            continue
        item["private"] = keep("later_" + name, **arrays)
        item["utc_start_stop"] = [int(arrays["time"][0]), int(arrays["time"][-1])]
        u = arrays["velocity"].astype(float)
        q = arrays["target"]
        item["directions"] = cases(z, meta, u, q, baseline)
        print(name, item["directions"]["totals"], flush=True)
        tested = item["depth"] = {}
        for kind in KINDS:
            r = tested[kind] = {}
            for label, single in (("exact", False), ("single", True)):
                a = evaluate_mesh(z, meta, u, q, kind, single)
                r[label] = a
                print(
                    kind,
                    label,
                    a["passes"],
                    a["wrong_launch"],
                    a["wrong_profile"],
                    a["flux_miss"],
                    a["peaks"]["max_closure_error_m3s"],
                    a["max_speed_ratio"],
                    flush=True,
                )
        table = item["split"] = {
            k: split.trial(z, contact, u, q, 0.01, "solve")
            for k, contact in contacts(meta).items()
        }
        print(
            "subedges",
            sum(x.get("passes", False) for x in table.values()),
            sum(x.get("launch_errors", 0) for x in table.values()),
        )
    save("transfer", report)


if __name__ == "__main__":
    main()
