"""Post-outcome descriptive decomposition with separate physical units.

All 78 frozen sensitivity pairs are included. No new accuracy or acceptance
criterion is introduced. Frozen mixed-unit aggregates remain unchanged.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import tempfile

import numpy as np

SPEC = importlib.util.spec_from_file_location("coupled_download", Path(__file__).with_name("reproduce_coupled.py"))
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)


def metric(a, b):
    delta = b - a
    return {"mean_signed": float(np.mean(delta)), "rms": float(np.sqrt(np.mean(delta ** 2))),
            "max_abs": float(np.max(np.abs(delta))), "final_signed": float(delta[-1])}


def decompose(a, b):
    common, ia, ib = np.intersect1d(a["time_s"], b["time_s"], return_indices=True)
    result = {"common_time_count": len(common), "owners": {}, "ports": {}}
    for quantity, unit in (("volume_m3", "m3"), ("salt_psum3", "psu m3"), ("dye_kg", "kg")):
        values = [np.column_stack((d["basin_" + quantity].sum(axis=2), d["gate_" + quantity].sum(axis=(1, 2)))) for d in (a, b)]
        result["owners"][quantity] = {"unit": unit, "fine_minus_coarse": {
            name: metric(values[0][ia, j], values[1][ib, j]) for j, name in enumerate(("Bay", "coast", "channel"))}}
    cumulative = []
    for data in (a, b):
        port = data["port_amounts"].sum(axis=2)
        cumulative.append(np.concatenate((np.zeros_like(port[:1]), np.cumsum(port, axis=0)), axis=0))
    for port, name in enumerate(("Bay_channel", "channel_coast")):
        result["ports"][name] = {}
        for j, (quantity, unit) in enumerate((("water_in", "m3"), ("water_out", "m3"),
                                             ("salt_in", "psu m3"), ("salt_out", "psu m3"),
                                             ("dye_in", "kg"), ("dye_out", "kg"))):
            result["ports"][name][quantity] = {"unit": unit, "orientation": "in/out relative to channel",
                "fine_minus_coarse": metric(cumulative[0][ia, port, j], cumulative[1][ib, port, j])}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--temporary-parent", type=Path)
    parser.add_argument("--output", type=Path, help="New receipt only; default stdout")
    parser.add_argument("--check", type=Path, help="Compare an existing retained report without writing")
    args = parser.parse_args()
    report = {"classification": "Post-outcome descriptive decomposition; no new pass/fail or truth reference",
              "scope": "All 78 pairs. Each owner and port quantity/direction stays separate; original mixed-unit aggregate is not a physical norm.",
              "source_sha256": R.sha(Path(__file__)), "comparisons": []}
    with tempfile.TemporaryDirectory(prefix="gate-coupled-components-", dir=args.temporary_parent) as temp:
        raw, source, _, _, _ = R.unpack(Path(temp))
        sensitivity = R.load(source / "coupled_sensitivity.py", "frozen_sensitivity_components")
        for scheme in ("DonorCell", "LimitedLinearMinmod"):
            for pair in sensitivity.pairs():
                a, b = [sensitivity.S.arrays(raw / "results" / scheme / pair[k]) for k in ("coarse", "fine")]
                report["comparisons"].append({"scheme": scheme, **pair, **decompose(a, b)})
    if args.check:
        print(json.dumps(R.compare_values(report, R.read(args.check)), indent=2))
    elif args.output:
        with args.output.open("x") as stream:
            json.dump(report, stream, indent=2, allow_nan=False)
            stream.write("\n")
        print(json.dumps({"comparisons": len(report["comparisons"]), "output": str(args.output)}))
    else:
        print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
