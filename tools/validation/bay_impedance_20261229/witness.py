"""Compact replay of all published boundary sums from the stored endpoint values."""

import numpy as np
from fdmr_plugins.fvcom.flux import edge_normals

from wave_fields import LAB, digest, load, lock, read, save, tide


def verify(archive, row):
    z = np.load(archive, allow_pickle=False)
    depth = z["depth"]
    area = np.maximum(depth.mean(2), 0.0)
    vel = z["velocity"]
    norm = z["normal"]
    sums = {}
    for key, x in (("native", vel), ("wide", vel.astype(float))):
        flow = -np.sum(0.5 * (x[:, :, 0] + x[:, :, 1]) * norm, axis=2) * area
        grouped = np.column_stack(
            [flow[:, z["owners"] == i].sum(axis=1) for i in range(31)]
        )
        failures = np.argwhere(
            abs(grouped - z["target"]) > (0.0001 + 0.00001 * abs(z["target"]))
        )
        assert len(failures) == row["metrics"][key]["strict"]
        sums[key] = {"failures": [[int(z["rows"][a]), int(b)] for a, b in failures]}
    return sums


def main():
    results = {"identity": lock("evidence")}
    arithmetic = read("arithmetic")
    for case in ("trial", "original", "sleeve", "full"):
        if case == "trial":
            meta, name = read("wave")["trial"], "original"
        else:
            meta, name = read("reserve-" + case)["reference"], case
        z, _source, c = load(meta, name)
        edge = z.join
        depth = np.stack(
            [z.depth[edge] + tide(c, j)[0][edge] for j in range(len(c.rows))]
        )
        vel = c.ref[:, edge]
        path = LAB / ("edge-" + case + ".npz")
        normal = edge_normals(z, z.join.tolist())[:, 2:]
        with path.open("xb") as out:
            np.savez_compressed(
                out,
                rows=c.rows,
                time=z.t[c.rows],
                target=z.q[c.rows],
                nodes=edge,
                normal=normal,
                owners=z.owner,
                depth=depth,
                velocity=vel,
            )
        witness = verify(path, arithmetic[case])
        results[case] = {
            "file": path.name,
            "rows": len(c.rows),
            "edges": len(edge),
            "verified": witness,
            "sha256": digest(path),
        }
    save("evidence", results)


if __name__ == "__main__":
    main()
