"""Independent dense checks of rejected coastal gradients, without candidate imports."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument("slices", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
raw = args.slices.read_bytes()
data = json.loads(raw)
grid = np.arange(501) / 500
a, b = np.meshgrid(grid, grid)
inside = a + b <= 1
weights = np.column_stack((1 - a[inside] - b[inside], a[inside], b[inside]))
rows = []
for row in data["rows"]:
    xy, h, u, q = (np.asarray(row[key], float) for key in ("xy", "H", "u", "q"))
    matrix = xy[1:] - xy[0]
    gh = np.linalg.solve(matrix, h[1:] - h[0])
    gu = np.linalg.solve(matrix, u[1:] - u[0]).T
    gq = np.linalg.solve(matrix, q[1:] - q[0]).T
    depth, transport = weights @ h, weights @ q
    gradients = gu + gq / depth[:, None, None] - transport[:, :, None] * gh / depth[:, None, None] ** 2
    norm = np.linalg.norm(gradients, axis=(1, 2))
    at = int(norm.argmax())
    value = float(norm[at])
    ratio = value / row["control_global_gradient"]
    if not ratio > 2:
        raise ValueError("Independent lower bound does not establish rejection")
    if value > row["reported_gradient"] + 1e-12:
        raise ValueError("Independent lower bound exceeds reported global maximum")
    rows.append({"label": row["label"], "triangle": row["triangle"],
                 "independent_gradient_s_inv": value, "independent_ratio": ratio,
                 "reported_gradient_s_inv": row["reported_gradient"],
                 "difference_s_inv": value - row["reported_gradient"],
                 "barycentric_maximum": weights[at].tolist(), "rejection_confirmed": True})
result = {"passed": True, "input_sha256": hashlib.sha256(raw).hexdigest(),
          "audit_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          "cases": len(rows), "samples_per_triangle": len(weights), "rows": rows,
          "method": "Separate Cartesian 2x2 gradient solves at 125751 barycentric points per retained triangle; no producer imports or stationary-polynomial extrema.",
          "limitation": "Checks rejected slices, not the entire assembled field or all-time maximum. A sampled lower bound above the retained limit is sufficient to confirm rejection."}
args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k: v for k, v in result.items() if k != "rows"}))
