"""Diagnose summation precision on the same stored endpoint velocities."""

from math import fsum
from types import SimpleNamespace

import numpy as np
from fdmr_plugins.fvcom.flux import edge_flux, edge_normals

from wave_fields import load, lock, read, save, tide
from whole_batch import execute


def section(z, vector, v, h):
    a, b = z.join.T
    status = edge_flux(z, vector, v[:, 0], v[:, 1], h)
    x = v.astype(float)
    double = edge_flux(z, vector, x[:, 0], x[:, 1], h)
    depth = 0.5 * (z.depth[a] + z.depth[b] + h[a] + h[b])
    width = np.maximum(depth, 0.0)
    unit = vector[:, 2:]
    terms = (
        np.sum(unit * x[a], axis=1) * 0.5 + np.sum(unit * x[b], axis=1) * 0.5
    ) * width
    actual = []
    for j, (i, k) in enumerate(z.join):
        count = fsum((float(z.depth[i]), float(z.depth[k]), float(h[i]), float(h[k])))
        vals = [float(v[node, d]) * unit[j, d] for node in (i, k) for d in (0, 1)]
        actual.append(0.25 * fsum(vals) * max(0.0, count))
    expected = -np.asarray(
        [
            fsum(value for s, value in zip(z.owner, actual, strict=True) if s == i)
            for i in range(int(max(z.owner)) + 1)
        ]
    )

    def grouping(q):
        return -np.asarray([q[z.owner == i].sum() for i in range(len(expected))])

    return {
        "native": grouping(status),
        "wide": grouping(double),
        "separate": grouping(terms),
        "reference": expected,
    }


def evaluate(meta, name):
    z, _source, c = load(meta, name)
    normals = edge_normals(z, z.join.tolist())
    tests = {}
    details = []
    for j, row in enumerate(c.rows):
        y = z.q[row]
        v = c.ref[j]
        level, ambient = tide(c, j)
        methods = section(z, normals, v, level)
        threshold = 0.0001 + 0.00001 * abs(y)
        for k, item in methods.items():
            err = abs(item - y)
            keep = tests.setdefault(
                k,
                {
                    "n": 0,
                    "strict": 0,
                    "released": 0,
                    "largest_error": 0.0,
                    "arithmetic": 0.0,
                },
            )
            keep["n"] += len(y)
            keep["strict"] += int((err > threshold).sum())
            keep["released"] += int((err > 0.01 + 0.000002 * abs(y)).sum())
            keep["largest_error"] = max(keep["largest_error"], float(max(err)))
            keep["arithmetic"] = max(
                keep["arithmetic"], float(max(abs(item - methods["reference"])))
            )
        failed = np.flatnonzero(abs(methods["native"] - y) > threshold)
        if not len(failed):
            continue
        inputs = {row: {"u": ambient[:, 0], "v": ambient[:, 1], "level": level}}
        direct, _ = execute(z, inputs, np.array([row]), False)
        trial, info = execute(z, inputs, np.array([row]), True)

        def output(result, row=row):
            return np.column_stack([result["data"][row][k] for k in ("u", "v")])

        assert np.array_equal(output(direct), v)
        assert np.array_equal(methods["native"], direct["after"][0])
        candidate = output(trial)
        final = section(z, normals, candidate, level)
        for i in failed:
            edges = z.join[z.owner == i]
            lengths = np.linalg.norm(normals[z.owner == i, 2:], axis=1)
            area = np.maximum((z.depth + level)[edges].mean(1), 0.0)
            details.append(
                {
                    "row": int(row),
                    "time": int(z.t[row]),
                    "segment": int(i),
                    "faces": len(edges),
                    "area_m2": float(area @ lengths),
                    "target": float(y[i]),
                    "threshold": float(threshold[i]),
                    "original": {k: float(a[i] - y[i]) for k, a in methods.items()},
                    "iterative": {k: float(a[i] - y[i]) for k, a in final.items()},
                    "iterative_path": info["steps"],
                    "nodes": edges.tolist(),
                    "stored": v[edges].tolist(),
                    "trial_values": candidate[edges].tolist(),
                }
            )
    print(
        name,
        len(c.rows),
        {k: r["strict"] for k, r in tests.items()},
        [d["segment"] for d in details],
    )
    return {"metrics": tests, "events": details}


def examples():
    z = SimpleNamespace(
        depth=np.array([8.0, 8.0, 8.0, 8.0]),
        join=np.array([[0, 1], [2, 3]]),
        owner=np.array([0, 1]),
    )
    v = np.array(
        [[1.0, 0.0], [2.0**-24, 0.0], [-1.0, 0.0], [-(2.0**-24), 0.0]], np.float32
    )
    vectors = np.array([[0.0, 1.0, 512.0, 0.0], [2.0, 3.0, 512.0, 0.0]])
    x = section(z, vectors, v, np.zeros(4))
    assert np.any(x["native"] != x["reference"])
    assert np.array_equal(x["wide"], x["reference"]) and np.array_equal(
        x["separate"], x["reference"]
    )
    return {k: v.tolist() for k, v in x.items()}


def main():
    outcome = {"identity": lock("arithmetic"), "fixture": examples()}
    outcome["trial"] = evaluate(read("wave")["trial"], "original")
    for name in ("original", "sleeve", "full"):
        outcome[name] = evaluate(read("reserve-" + name)["reference"], name)
    save("arithmetic", outcome)


if __name__ == "__main__":
    main()
