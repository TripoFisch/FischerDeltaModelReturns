"""Reproduce registered alternatives on one immutable paired issue."""

import argparse
from pathlib import Path

import cell_trial as trial
from bernstein import Bernstein
from control_volumes import Halves
from limiter import Limited
from neighborhood import Neighborhood
from profile_transfer import Profile

STUDIES = {
    "limited": ("reduce", "relax"),
    "neighbors": ("reduce", "relax", "total"),
    "profiles": ("relax", "total"),
    "halves": ("whole", "halves"),
    "tangents": ("tangential", "interior"),
    "ports": ("open",),
}


def candidate(study, name, mesh, keys, ed, times):
    if study == "limited":
        return Limited(mesh, keys, strict=name == "reduce")
    geo = ed.geometry["bay" if keys[0] == "delta" else "coast"]
    if study == "neighbors":
        return Neighborhood(mesh, keys, name, geo, times)
    if study == "profiles":
        return Profile(mesh, keys, name, geo, times)
    if study == "halves":
        return Halves(mesh, keys, "relax", geo, times, independent=name == "halves")
    return Bernstein(
        mesh, keys, "relax", geo, times, interior=name == "interior", ports=study == "ports"
    )


def eligible(study, row, d):
    if set(d["hourly_status"]).difference({"Solved", "unneeded"}):
        return False
    if not (
        row["peak_ratio"] <= 1.01
        and row["integrated_energy_ratio"] <= 1.01
        and row["critical"] == row["dry"] == 0
        and row["maximum_interior_jump_m_s"] < 1e-7
        and row["wall_speed_m_s"] < 1e-7
    ):
        return False
    if study == "limited":
        return True
    if study in ("profiles", "neighbors"):
        if d["total_sign_flips_both_sides"]:
            return False
        return study == "neighbors" or (
            d["max_adjusted_transfer_m3_s"] < 0.01 and d["highest_adjusted_froude_bound"] < 1
        )
    if d["failures"] or d["max_jump_smooth_m_s"] >= 1e-7 or d["highest_adjusted_froude_bound"] >= 1:
        return False
    if study == "halves":
        return True
    if (
        d["failed_triangles"]
        or d["max_lift_transfer_bound_m3_s"] >= 1e-7
        or d["max_affected_hour_ratio"] > 1.01
    ):
        return False
    return study == "tangents" or (
        d["added_open_reversals"] == 0 and d["max_lift_normal_m_s"] < 1e-7
    )


def run(study, source, changed, steps):
    outputs = {}
    ed, _, clocks, _, _, _, full, *_ = trial.shared_inputs(source)
    times = [
        trial.utc(t) for t in full[trial.windows(full, max(clocks.values()))["forecast"]][:steps]
    ]
    for name in STUDIES[study]:
        created = []

        def factory(mesh, keys, name=name, created=created):
            x = candidate(study, name, mesh, keys, ed, times)
            created.append(x)
            return x

        result = trial.main(source, changed, steps, factory, ("delivered", "hybrid"))
        data = result["methods"]["hybrid"]
        meshes = zip(("bay", "coast"), created[-2:], strict=True)
        data["limiter"] = {k: g.summary() for k, g in meshes}
        valid = data["failed_budget_hours"] == 0 and all(
            eligible(study, data[k], data["limiter"][k]) for k in ("bay", "coast")
        )
        label = (
            "relaxed_only_pass"
            if study in ("limited", "profiles", "neighbors")
            else "half_volume_pass"
        )
        data[label] = bool(valid)
        outputs[name] = result
        print(study, name, valid, flush=True)
        if study == "tangents" and valid:
            break
    return outputs


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("study", choices=tuple(STUDIES))
    for k in ("source", "changed", "output"):
        p.add_argument(k, type=Path)
    p.add_argument("--steps", type=int, default=336)
    a = p.parse_args()
    trial.save(a.output, run(a.study, a.source, a.changed, a.steps))
