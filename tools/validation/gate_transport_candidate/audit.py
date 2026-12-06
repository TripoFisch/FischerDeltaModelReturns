"""Read-only reconstruction of actual booked scalar witnesses; no producer imports."""
import importlib.util
from pathlib import Path

import numpy as np

SPEC = importlib.util.spec_from_file_location("candidate_score_reference", Path(__file__).with_name("score.py"))
S = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(S)
NAMES = ("reconstructed", "zero_slope", "no_outflow", "dispersion_fallback", "port_fallback",
         "topology_fallback", "junction_buffer_fallback", "dry_fallback", "donor_budget_fallback",
         "invalid_partition_fallback")


class Checks:
    def __init__(self):
        self.metrics, self.failures, self.count = {}, set(), 0

    def close(self, name, actual, expected, atol=S.ABS, rtol=S.REL):
        a, b = np.broadcast_arrays(np.asarray(actual), np.asarray(expected))
        S.require(np.isfinite(a).all() and np.isfinite(b).all(), name + ": nonfinite")
        delta = np.abs(a - b)
        excess = float(np.max(delta - (atol + rtol * np.maximum(np.abs(a), np.abs(b))), initial=0.))
        row = self.metrics.setdefault(name, {"comparisons": 0, "max_abs_error": 0., "max_excess": 0.})
        row["comparisons"] += int(a.size)
        row["max_abs_error"] = max(row["max_abs_error"], float(np.max(delta, initial=0.)))
        row["max_excess"] = max(row["max_excess"], excess)
        self.count += int(a.size)
        if excess > 0:
            self.failures.add(name)


def strips(volumes, inventories, outgoing, candidate):
    """Independent trapezoidal integration in volume coordinates, L/C/R order."""
    vl, v, vr = map(float, volumes)
    ml, m, mr = map(float, inventories)
    left, right = map(float, outgoing)
    S.require(min(vl, v, vr) > 0 and left >= 0 and right >= 0 and left + right <= v,
              "unsupported or overdrawn witness donor")
    cl, ci, cr = ml / vl, m / v, mr / vr
    a, b = (ci - cl) / ((vl + v) / 2), (cr - ci) / ((v + vr) / 2)
    slope = min(a, b) if a > 0 and b > 0 else max(a, b) if a < 0 and b < 0 else 0.
    reconstructed = candidate and slope != 0 and left + right > 0
    if not reconstructed:
        return np.array([left * ci, right * ci, m * (1 - min((left + right) / v, 1.))]), False

    def integral(lo, hi):
        return (hi - lo) * ((ci + slope * lo) + (ci + slope * hi)) / 2

    return np.array([integral(-v / 2, -v / 2 + left), integral(v / 2 - right, v / 2),
                     integral(-v / 2 + left, v / 2 - right)]), True


def indexed(rows, key):
    out = {}
    for row in rows:
        identity = key(row)
        S.require(identity not in out, "duplicate witness/audit identity")
        out[identity] = row
    return out


def audit_case(directory):
    directory = Path(directory)
    meta = S.read_json(directory / "metadata.json")
    S.require(meta["comparison_plan_sha256"] == S.COMPARISON_PLAN_SHA, "audit comparison plan differs")
    scheme = meta["scheme"]
    S.require(scheme in S.SCHEMES, "audit scheme missing")
    candidate = scheme == "LimitedLinearMinmod"
    n, volume = int(4000 / meta["dx_m"]), 10000 * meta["dx_m"]
    steps = S.table(directory / "steps.csv")
    start, dt = S.numbers(steps, "t0_s"), S.numbers(steps, "dt_s")
    times = np.arange(9) * 5589.
    first = np.isclose(start[:, None], times[:-1], atol=1e-7, rtol=0).any(axis=1)
    last = np.isclose((start + dt)[:, None], times[1:], atol=1e-7, rtol=0).any(axis=1)
    witness = set(map(int, np.flatnonzero(first | last)))
    S.require(meta["witness_steps"] == sorted(witness), "declared witness schedule differs")
    audit = indexed(S.table(directory / "scalar_audit.csv"), lambda r: (int(r["step"]), r["profile"]))
    S.require(set(audit) == {(i, p) for i in range(len(steps)) for p in S.PROFILES}, "incomplete step audits")
    check = Checks()
    totals = {p: {scalar: dict.fromkeys(NAMES, 0) for scalar in ("salt", "dye")} for p in S.PROFILES}
    for (step, profile), row in audit.items():
        check.close("audit_clock", [float(row["t0_s"]), float(row["dt_s"])], [start[step], dt[step]], 1e-7, 0)
        S.require(int(row["cell_layers"]) == n * 2, "wrong audit cell support")
        S.require(int(row["observer_parity_checked"]) == int(step in witness), "missing observer parity check")
        for scalar in ("salt", "dye"):
            counts = [int(row[f"{scalar}_{key}"]) for key in NAMES]
            S.require(min(counts) >= 0 and sum(counts) == (2 * n if candidate else 0), "incomplete decision counts")
            S.require(not any(counts[3:]), "unexpected fallback in uniform wet zero-closure control")
            for key, value in zip(NAMES, counts):
                totals[profile][scalar][key] += value
        check.close("step_water", [float(row[f"volume{k}_m3"]) for k in (0, 1)], volume * n)
        check.close("step_salt", [float(row[f"salt{k}_psum3"]) for k in (0, 1)], volume * n * 30)
        check.close("step_dye", [float(row[f"dye{k}_kg"]) for k in (0, 1)], 50.)
        check.close("step_salt_concentration", [float(row["min_salt_psu"]), float(row["max_salt_psu"])], 30.)
        lo, hi = float(row["min_dye_kgm3"]), float(row["max_dye_kgm3"])
        S.require(np.isfinite([lo, hi]).all() and 0 <= lo <= hi, "invalid step concentration bounds")
        initial = S.exact_mass(np.arange(n) * meta["dx_m"], (np.arange(n) + 1) * meta["dx_m"], profile, 0.)
        check.close("step_lower_bound", max(float(initial.min()) - lo * volume, 0.), 0.)
        check.close("step_upper_bound", max(hi * volume - float(initial.max()), 0.), 0.)

    def witness_key(r, index):
        return int(r["step"]), r["profile"], int(r[index]), int(r["layer"])

    cells = indexed(S.table(directory / "witness_cells.csv"), lambda r: witness_key(r, "cell"))
    faces = indexed(S.table(directory / "witness_faces.csv"), lambda r: witness_key(r, "face"))
    expected = {(i, p, c, k) for i in witness for p in S.PROFILES for c in range(n) for k in (0, 1)}
    S.require(set(cells) == expected and set(faces) == expected, "incomplete whole-grid witness")
    snapshots = indexed(S.table(directory / "snapshots.csv"),
                        lambda r: (int(np.argmin(abs(times - float(r["time_s"])))), r["profile"], int(r["cell"]), int(r["layer"])))
    for step in sorted(witness):
        for profile in S.PROFILES:
            initial = np.empty((n, 2, 3))
            kept, incoming = np.empty((n, 2, 2)), np.empty((n, 2, 2))
            horizontal, final = np.empty_like(initial), np.empty_like(initial)
            flags = np.empty((n, 2, 2), dtype=int)
            flux = np.empty_like(initial)
            for c in range(n):
                for k in (0, 1):
                    row, face = cells[step, profile, c, k], faces[step, profile, c, k]
                    for r in (row, face):
                        check.close("witness_clock", [float(r["t0_s"]), float(r["dt_s"])], [start[step], dt[step]], 1e-7, 0)
                    S.require(int(face["from_cell"]) == c and int(face["to_cell"]) == (c + 1) % n, "wrong face mapping")
                    for name, target in (("initial", initial), ("horizontal", horizontal), ("final", final)):
                        target[c, k] = [float(row[f"{name}_{field}"]) for field in ("volume_m3", "salt_psum3", "dye_kg")]
                    kept[c, k] = [float(row[f"retained_{f}"]) for f in ("salt_psum3", "dye_kg")]
                    incoming[c, k] = [float(row[f"incoming_{f}"]) for f in ("salt_psum3", "dye_kg")]
                    flags[c, k] = [int(row[f"{s}_reconstructed"]) for s in ("salt", "dye")]
                    flux[c, k] = [float(face[f]) for f in ("accepted_water_m3", "salt_psum3", "dye_kg")]
                    check.close("requested_water_identity", float(face["requested_water_m3"]), float(steps[step][f"requested_q{k}_m3s"]) * dt[step])
                    check.close("accepted_water_identity", flux[c, k, 0], float(steps[step][f"accepted_q{k}_m3s"]) * dt[step])
            S.require(np.isfinite(initial).all() and np.all(initial >= 0) and np.all(initial[..., 0] > 0), "invalid initial witness")
            for array in (kept, incoming, horizontal, final):
                S.require(np.isfinite(array).all() and np.all(array >= 0), "invalid booked witness inventory")
            check.close("horizontal_water", horizontal[..., 0], initial[..., 0] + np.roll(flux[..., 0], 1, axis=0) - flux[..., 0])
            check.close("post_horizontal_inventory", horizontal[..., 1:], kept + incoming)
            check.close("closed_vertical_identity", final, horizontal, 0., 0.)
            check.close("owner_conservation", horizontal, initial + np.roll(flux, 1, axis=0) - flux)
            expected_incoming = np.maximum(np.roll(flux[..., 1:], 1, axis=0), 0) + np.maximum(-flux[..., 1:], 0)
            check.close("same_booked_face_incoming", incoming, expected_incoming)
            outgoing = np.empty((n, 2, 2, 2))  # cell/layer/scalar/left-right
            predicted_flags = np.zeros_like(flags)
            for c in range(n):
                l, r = (c - 1) % n, (c + 1) % n
                for k in (0, 1):
                    amounts = [max(-flux[l, k, 0], 0), max(flux[c, k, 0], 0)]
                    for scalar in (0, 1):
                        parts, flag = strips(initial[[l, c, r], k, 0], initial[[l, c, r], k, scalar + 1], amounts, candidate)
                        outgoing[c, k, scalar] = parts[:2]
                        predicted_flags[c, k, scalar] = flag
                        check.close("independent_strip_retained", kept[c, k, scalar], parts[2])
                        check.close("independent_partition_closure", parts.sum(), initial[c, k, scalar + 1])
            check.close("reconstruction_flags", flags, predicted_flags, 0., 0.)
            for c in range(n):
                for k in (0, 1):
                    expected_flux = outgoing[c, k, :, 1] if flux[c, k, 0] >= 0 else -outgoing[(c + 1) % n, k, :, 0]
                    check.close("independent_strip_face", flux[c, k, 1:], expected_flux)
            for scalar, index in (("salt", 0), ("dye", 1)):
                check.close("witness_reconstructed_count", flags[..., index].sum(), int(audit[step, profile][f"{scalar}_reconstructed"]), 0., 0.)
            for time, state in ((start[step], initial), (start[step] + dt[step], final)):
                j = int(np.argmin(abs(times - time)))
                if abs(times[j] - time) <= 1e-7:
                    snap = np.array([[[float(snapshots[j, profile, c, k][f]) for f in ("volume_m3", "salt_psu_m3", "dye_kg")]
                                      for k in (0, 1)] for c in range(n)])
                    check.close("witness_snapshot_link", state, snap, 0., 0.)
    return {"status": "pass" if not check.failures else "fail", "scheme": scheme,
            "checks": check.count, "metrics": check.metrics, "failures": sorted(check.failures),
            "witness_steps": sorted(witness), "witness_cell_rows": len(cells), "witness_face_rows": len(faces),
            "decision_counts": totals,
            "scope": "All step summaries and every declared whole-grid transition; intermediate full cell arrays are not retained",
            "input_sha256": {p: S.sha(directory / p) for p in ("scalar_audit.csv", "witness_cells.csv", "witness_faces.csv")}}
