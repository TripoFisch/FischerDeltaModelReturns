"""Read-only original refinement comparisons, with explicit physical support.

Owner totals and cumulative transfers need no invented grid/layer mapping.
Raw field comparisons are restricted to identical cell and layer layouts.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("coupled_difference_checks", HERE / "coupled_score.py")
S = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(S)


def pairs():
    out = []

    def add(kind, a, b):
        out.append({"kind": kind, "coarse": a, "fine": b})
    for n in (1, 2, 4, 8):
        for a, b in ((120, 60), (60, 30)):
            add("exchange_step", f"primary/tide_top-l{n}-dt{a}", f"primary/tide_top-l{n}-dt{b}")
    for family in ("tide_top", "tide_bottom", "still_homogeneous", "still_stratified", "density_exchange"):
        sequence = (2, 4, 8) if family in ("still_stratified", "density_exchange") else (1, 2, 4, 8)
        for a, b in zip(sequence, sequence[1:]):
            add("layer_count", f"primary/{family}-l{a}-dt60", f"primary/{family}-l{b}-dt60")
    add("exchange_step", "primary/tide_mixing-l4-dt60", "primary/tide_mixing-l4-dt30")
    chains = [
        ["primary/tide_top-l4-dt30", "refinement/tide_dt15-l4-dt15"],
        ["primary/tide_dx-l4-dt60", "refinement/tide_dx250-l4-dt30", "fine_grid/tide_dx250-l4-dt15"],
        ["refinement/tide_dx125-l4-dt60", "refinement/tide_dx125-l4-dt30", "fine_grid/tide_dx125-l4-dt15", "fine_grid/tide_dx125-l4-dt7.5"],
        ["primary/density_exchange-l2-dt60", "refinement/density_exchange-l2-dt30", "refinement/density_exchange-l2-dt15"],
    ]
    for chain in chains:
        for a, b in zip(chain, chain[1:]):
            add("exchange_step", a, b)
    for dt, group in ((30, "refinement"), (15, "fine_grid")):
        add("native_courant", f"{group}/tide_dx125-l4-dt{dt}", f"fine_cfl/tide_dx125-l4-dt{dt}")
    grids = [
        ["primary/tide_top-l4-dt60", "primary/tide_dx-l4-dt60", "refinement/tide_dx125-l4-dt60"],
        ["primary/tide_top-l4-dt30", "refinement/tide_dx250-l4-dt30", "refinement/tide_dx125-l4-dt30"],
        ["refinement/tide_dt15-l4-dt15", "fine_grid/tide_dx250-l4-dt15", "fine_grid/tide_dx125-l4-dt15"],
    ]
    for chain in grids:
        for a, b in zip(chain, chain[1:]):
            add("cell_length", a, b)
    add("boundary_tolerance", "primary/tide_top-l4-dt60", "primary/tide_tolerance-l4-dt60")
    return out


def owner_totals(data):
    result = {}
    for quantity in ("volume_m3", "salt_psum3", "dye_kg"):
        result[quantity] = np.column_stack((data["basin_" + quantity].sum(axis=2), data["gate_" + quantity].sum(axis=(1, 2))))
    return result  # Columns: Bay, coastal storage, channel.


def compare(root, pair):
    a, b = root / pair["coarse"], root / pair["fine"]
    ca, cb = S.read(a / "declaration.json"), S.read(b / "declaration.json")
    da, db = S.arrays(a), S.arrays(b)
    common, ia, ib = np.intersect1d(da["time_s"], db["time_s"], return_indices=True)
    S.require(len(common) > 0, "no common comparison times")
    oa, ob = owner_totals(da), owner_totals(db)
    result = {**pair, "common_times_s": common.tolist(), "coarse_only_times_s": np.setdiff1d(da["time_s"], common).tolist(),
              "fine_only_times_s": np.setdiff1d(db["time_s"], common).tolist(), "owner_order": ["Bay", "coast", "channel"],
              "owner_differences": {q: S.field_difference(oa[q][ia], ob[q][ib]) for q in oa},
              "owner_final_fine_minus_coarse": {q: (ob[q][ib[-1]] - oa[q][ia[-1]]).tolist() for q in oa},
              "scope": "Numerical sensitivity, not error against truth. Layer count changes the initial top-10m release projection."}
    # Cumulative gross amounts are comparable across exchange steps without
    # interpolating interval fluxes or treating one large interval as one small one.
    cumulative = []
    for data in (da, db):
        port = data["port_amounts"].sum(axis=2)
        cumulative.append(np.concatenate((np.zeros_like(port[:1]), np.cumsum(port, axis=0)), axis=0))
    result["cumulative_port_difference"] = S.field_difference(cumulative[0][ia], cumulative[1][ib])
    same = ca["cell_lengths_m"] == cb["cell_lengths_m"] and ca["layers"] == cb["layers"]
    result["same_cell_layer_layout"] = same
    result["raw_field_differences"] = {}
    if same:
        for key in ("gate_volume_m3", "gate_salt_psum3", "gate_dye_kg", "gate_face_velocity_ms", "gate_face_flow_m3s"):
            result["raw_field_differences"][key] = S.field_difference(da[key][ia], db[key][ib])
    else:
        result["raw_field_scope"] = "No cross-grid/depth mapping invented; compare complete owner inventories and integrated port amounts only."
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    declared = pairs()
    result = {"classification": "Same frozen coupled cases; descriptive numerical sensitivity with all signs retained",
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "pairs": declared,
              "comparisons": [], "errors": []}
    for scheme in ("DonorCell", "LimitedLinearMinmod"):
        for pair in declared:
            try:
                row = compare(args.directory / scheme, pair)
                row["scheme"] = scheme
                result["comparisons"].append(row)
            except (ValueError, OSError, KeyError) as error:
                result["errors"].append({"scheme": scheme, **pair, "error": str(error)})
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"pairs_per_scheme": len(declared), "comparisons": len(result["comparisons"]), "errors": result["errors"]}))
    return int(bool(result["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
