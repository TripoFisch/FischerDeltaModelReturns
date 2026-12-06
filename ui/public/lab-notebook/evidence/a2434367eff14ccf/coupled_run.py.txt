"""Execute immutable historical synthetic declarations with an explicit selector.

The prior harness and coupler are imported without edits. Wrappers only select
the scheme and retain last-accepted-step diagnostic counts; no equation or
boundary iteration is reimplemented here.
"""
import argparse
import copy
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "gate_coupling_prototype"
GROUPS = {"primary": ("plan.json", "d"), "refinement": ("plan-refinement.json", "e"),
          "fine_grid": ("plan-fine-grid.json", "f"), "fine_cfl": ("plan-fine-cfl.json", "g")}
NAMES = ("reconstructed", "zero_slope", "no_outflow", "dispersion_fallback", "port_fallback",
         "topology_fallback", "junction_buffer_fallback", "dry_fallback", "donor_budget_fallback",
         "invalid_partition_fallback")


def load_prior():
    spec = importlib.util.spec_from_file_location("coupling", PRIOR / "coupling.py")
    coupling = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = coupling
    spec.loader.exec_module(coupling)
    spec = importlib.util.spec_from_file_location("unchanged_gate_run", PRIOR / "run.py")
    run = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(run)
    return coupling, run


def declarations(run):
    for group, (filename, _) in GROUPS.items():
        plan = json.loads((PRIOR / filename).read_text())
        for case in run.declarations(plan):
            yield group, case, False
            if case["family"] == "density_exchange":
                zero = copy.deepcopy(case)
                zero.update(id=case["id"] + "-zero-dye", release_kg=0., constant_tracer_kgm3=0.)
                yield group, zero, True


def write_counts(path, rows):
    fields = ["step", "start_s", "end_s", "substeps", "iterations", "native_audit_available"]
    fields += [f"{scalar}_{name}" for scalar in ("salt", "dye") for name in NAMES]
    with path.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--scheme", choices=("DonorCell", "LimitedLinearMinmod"), required=True)
    args = parser.parse_args()
    frozen = json.loads((HERE / "plan-coupled.json").read_text())
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    for name, expected in {**frozen["original_plan_files_sha256"], **frozen["immutable_harness_files_sha256"]}.items():
        assert digest(PRIOR / name) == expected, name
    coupling, run = load_prior()
    original_make, original_step = run.make, coupling.CoupledColumns.step
    primary, rows = [], []

    def make(case):
        model = original_make(case)
        if args.scheme == "LimitedLinearMinmod":
            model.block.set_transport_scheme(args.scheme)
            assert model.block.transport_scheme() == args.scheme
        else:
            assert not hasattr(model.block, "set_transport_scheme"), "baseline must be untouched binding"
        primary[:] = [model]
        return model

    def step(model, *a, **kw):
        start = model.time_s
        report = original_step(model, *a, **kw)
        if primary and model is primary[0]:
            available = hasattr(model.block, "transport_audit")
            row = dict(step=len(rows), start_s=start, end_s=model.time_s, substeps=report["substeps"],
                       iterations=report["iterations"], native_audit_available=int(available))
            audit = model.block.transport_audit() if available else {}
            for scalar in ("salt", "dye"):
                for name in NAMES:
                    # Empty values denote unavailable diagnostics on untouched baseline.
                    row[f"{scalar}_{name}"] = audit[scalar][name] if available else ""
            rows.append(row)
        return report

    run.make, coupling.CoupledColumns.step = make, step
    args.output.mkdir(parents=True, exist_ok=False)
    records = []
    for group, case, zero in declarations(run):
        folder = args.output / group
        folder.mkdir(exist_ok=True)
        rows.clear()
        result = run.run_case(case, folder / case["id"])
        write_counts(folder / case["id"] / "transport-audit.csv", rows)
        result.update(group=group, path=f"{group}/{case['id']}", scheme=args.scheme, zero_dye_copy=zero,
                      transport_audit_sha256=digest(folder / case["id"] / "transport-audit.csv"))
        records.append(result)
        run.write_json(args.output / "results.json", {"scheme": args.scheme, "cases": records,
                       "plan_sha256": digest(HERE / "plan-coupled.json")})
        print(json.dumps({"scheme": args.scheme, "case": result["path"], "status": result["status"]}), flush=True)
    assert len(records) == 47


if __name__ == "__main__":
    main()
