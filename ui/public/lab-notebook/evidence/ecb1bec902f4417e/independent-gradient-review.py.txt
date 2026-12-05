"""Independent local lower-bound check of four rejected E4 gradient cases."""
import hashlib
import json
from pathlib import Path

import numpy as np

root = Path(__file__).resolve().parent
source = root / "e4-failed-triangle-slices.json"
data = json.loads(source.read_text(encoding="utf-8"))
samples = np.arange(501) / 500
a, b = np.meshgrid(samples, samples)
keep = a + b <= 1
bary = np.column_stack((1 - a[keep] - b[keep], a[keep], b[keep]))
rows = []
for row in data["rows"]:
    xy, h, u, q = (np.asarray(row[k], float) for k in ("xy", "H", "u", "q"))
    matrix = xy[1:] - xy[0]
    gh = np.linalg.solve(matrix, h[1:] - h[0])
    gu = np.linalg.solve(matrix, u[1:] - u[0]).T
    gq = np.linalg.solve(matrix, q[1:] - q[0]).T
    point_h = bary @ h
    point_q = bary @ q
    gradient = gu + gq / point_h[:, None, None] - point_q[:, :, None] * gh / point_h[:, None, None] ** 2
    norm = np.sqrt(np.sum(gradient**2, axis=(1, 2)))
    where = int(np.argmax(norm))
    lower_bound = float(norm[where])
    ratio = lower_bound / row["control_global_gradient"]
    assert ratio > 2, (row["label"], ratio)
    assert lower_bound <= row["reported_gradient"] + 1e-12
    rows.append({
        "label": row["label"], "triangle": row["triangle"],
        "independent_sampled_gradient_lower_bound": lower_bound,
        "reported_gradient": row["reported_gradient"],
        "difference": lower_bound - row["reported_gradient"],
        "independent_lower_bound_ratio": ratio,
        "barycentric_at_maximum_sample": bary[where].tolist(),
        "unchanged_limit": 2, "failed_gate_confirmed": True,
    })
receipt = {
    "passed_review": True, "cases": 4, "samples_per_triangle": len(bary),
    "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    "slices_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "rows": rows,
    "scope": "Independent 2x2 affine-gradient solve and dense barycentric lower bound on retained worst-triangle fields. No import of candidate code or stationary-root finder, no new candidate or field solve.",
    "limitation": "This independently confirms the four reported rejections from the retained coefficient slices, including their disclosed fractional-endpoint reconstruction uncertainty. It does not prove the complete E4 assembly or global extremum for every triangle."
}
(root / "e4-independent-gradient-review.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
print(json.dumps(receipt, indent=2))
