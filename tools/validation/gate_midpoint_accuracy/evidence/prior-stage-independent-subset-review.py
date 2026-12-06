"""Independent read-only scalar edge/work reconstruction; no producer imports."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import hashlib
import json
import math
from pathlib import Path
import time
import numpy as np
from scipy.linalg import expm

HERE = Path(__file__).resolve().parent
ROOT = HERE / "returned/results-a"
CASES = ("prescribed-work", "finite-columns", "phase-m11-h0.25")
started = time.perf_counter()
records = []
for case in CASES:
    folder = ROOT / case
    d = json.loads((folder / "declaration.json").read_text())
    with np.load(folder / "witness.npz", allow_pickle=False) as z:
        a = {k: z[k] for k in z.files}
    n = len(d["storage_m2"])
    energy = []
    for eta, velocity in zip(a["eta_m"], a["velocity_ms"]):
        energy.append(.5 * (d["gravity"] * math.fsum(m * e * e for m, e in zip(d["storage_m2"], eta))
                           + math.fsum(area * dist * u * u for area, dist, u in zip(d["area_m2"], d["distance_m"], velocity))))
    maximum_water = maximum_momentum = maximum_face = maximum_work = 0.
    works = []
    checks = 0
    for i, dt in enumerate(np.diff(a["time_s"])):
        eta = .5 * (a["eta_m"][i] + a["eta_m"][i + 1])
        u = .5 * (a["velocity_ms"][i] + a["velocity_ms"][i + 1])
        heads = list(eta) + list(a["external_head_m"][i])
        owners = [[] for _ in range(n + d["external_nodes"])]
        boundary_work = []
        for f, (src, dst) in enumerate(d["edges"]):
            flow = a["face_amount_m3"][i, f]
            owners[src].append(-flow)
            owners[dst].append(flow)
            maximum_face = max(maximum_face, abs(flow - dt * d["area_m2"][f] * u[f]))
            residual = a["velocity_ms"][i + 1, f] - a["velocity_ms"][i, f] + dt * d["gravity"] / d["distance_m"][f] * (heads[dst] - heads[src])
            maximum_momentum = max(maximum_momentum, abs(residual))
            external_gradient = (heads[dst] if dst >= n else 0.) - (heads[src] if src >= n else 0.)
            boundary_work.append(-dt * d["gravity"] * d["area_m2"][f] * u[f] * external_gradient)
            checks += 2
        for cell in range(n):
            residual = d["storage_m2"][cell] * (a["eta_m"][i + 1, cell] - a["eta_m"][i, cell]) - math.fsum(owners[cell]) - dt * a["source_m3s"][i, cell]
            maximum_water = max(maximum_water, abs(residual))
            checks += 1
        work = math.fsum(boundary_work) + dt * d["gravity"] * math.fsum(eta[cell] * a["source_m3s"][i, cell] for cell in range(n))
        works.append(work)
        maximum_work = max(maximum_work, abs(energy[i + 1] - energy[i] - work))
        checks += 1
    record = {"case": case, "checks": checks, "max_cell_water_residual_m3": maximum_water,
              "max_face_amount_residual_m3": maximum_face, "max_momentum_residual_ms": maximum_momentum,
              "max_step_work_residual_m5_s2": maximum_work,
              "final_energy_work_residual_m5_s2": energy[-1] - energy[0] - math.fsum(works),
              "witness_sha256": hashlib.sha256((folder / "witness.npz").read_bytes()).hexdigest()}
    retained = next(r for r in json.loads((HERE / "returned/audit-c.json").read_text())["cases"] if r["id"] == case)
    assert maximum_water <= retained["tolerances"]["water_m3"]
    assert maximum_face <= retained["tolerances"]["water_m3"]
    assert maximum_momentum <= retained["tolerances"]["momentum_ms"]
    assert maximum_work <= retained["tolerances"]["energy_metric"]
    if case.startswith("phase"):
        fcount = len(d["edges"])
        generator = np.zeros((n + fcount, n + fcount))
        for f, (src, dst) in enumerate(d["edges"]):
            generator[src, n + f] -= d["area_m2"][f] / d["storage_m2"][src]
            generator[dst, n + f] += d["area_m2"][f] / d["storage_m2"][dst]
            generator[n + f, src] += d["gravity"] / d["distance_m"][f]
            generator[n + f, dst] -= d["gravity"] / d["distance_m"][f]
        exact = expm(a["time_s"][-1] * generator) @ np.r_[a["eta_m"][0], a["velocity_ms"][0]]
        difference = np.r_[a["eta_m"][-1], a["velocity_ms"][-1]] - exact
        weights = np.r_[d["gravity"] * np.array(d["storage_m2"]), np.array(d["area_m2"]) * d["distance_m"]]
        error = float(np.sqrt(np.sum(weights * difference ** 2) / (2 * energy[0])))
        record["expm_semidiscrete_relative_state_error"] = error
        record["difference_from_independent_eigen_auditor"] = error - retained["semidiscrete_relative_state_error"]
        assert abs(record["difference_from_independent_eigen_auditor"]) < 1e-10
    records.append(record)
print(json.dumps({"passed": True, "cases": records, "seconds": time.perf_counter() - started,
                  "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  "scope": "Three named fixed-coefficient cases, scalar per-edge/per-owner work bookkeeping at every step; phase reference independently reconstructed using full matrix exponential."}, indent=2))
