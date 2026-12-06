"""Warmed public native-API cost; no output or field access inside timing."""
import argparse
import hashlib
import itertools
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import time

CASES = ("homogeneous_channel", "stratified_channel", "stratified_junction")
VARIANTS = ("untouched", "candidate_default", "candidate_opt_in")
BATCH_STEPS = 100


def fixture(case, variant):
    import fdmr_py
    junction = case.endswith("junction")
    count, ports = (33, 4) if junction else (32, 2)
    cell = ([-20., 20.], [100., 100.], [100., 180.], 250.)
    faces = []
    if junction:
        for arm in range(4):
            start = len(faces)
            nodes = [0] + list(range(1 + arm * 8, 9 + arm * 8)) + [-arm - 1]
            for j, (a, b) in enumerate(zip(nodes, nodes[1:])):
                faces.append((a, b, 250., arm * 90., start + j - 1 if j else -1, start + j + 1 if j < 8 else -1))
    else:
        for j in range(count + 1):
            faces.append((j - 1 if j else -1, j if j < count else -2,
                          250., 90., j - 1 if j else -1, j + 1 if j < count else -1))
    block = fdmr_py.Layered([cell] * count, faces, ports, layers=4, manning=.025,
                           interfacial=.001, exchange=.0001, dispersion=0.)
    salt = [30.] * 4 if case.startswith("homogeneous") else [5., 15., 25., 32.]
    block.set_still(0., [-5., -10., -15.], salt)
    block.set_tracer([[.01 * i / count * (k + 1) for k in range(4)] for i in range(count)])
    if variant == "candidate_opt_in":
        block.set_transport_scheme("LimitedLinearMinmod")
    elif variant == "candidate_default":
        assert block.transport_scheme() == "DonorCell"
    else:
        assert not hasattr(block, "set_transport_scheme")
    levels = [.01, -.01, .005, -.005][:ports]
    boundaries = [("level", level, [-5., -10., -15.],
                   salt if case.startswith("homogeneous") else [s + .25 * j for s in salt])
                  for j, level in enumerate(levels)]
    dye = [[.001 * j] * 4 for j in range(ports)]
    args = (1., boundaries, boundaries, (0., 0.), (0., 0.), dye, dye)
    for _ in range(BATCH_STEPS):
        block.advance_transport(*args)
    block.save()
    return block, args


def sample(case, variant, batches):
    import fdmr_py
    block, args = fixture(case, variant)
    wall = cpu = 0.
    substeps = unstable = 0
    for _ in range(batches):
        block.restore()  # All reset/state access is outside the timed region.
        before_cpu, before_wall = time.process_time(), time.perf_counter()
        for _ in range(BATCH_STEPS):
            report = block.advance_transport(*args)
            substeps += report[0]
            unstable += report[1]
        wall += time.perf_counter() - before_wall
        cpu += time.process_time() - before_cpu
    state = {name: getattr(block, name)() for name in ("areas", "levels", "salt_mass", "tracer_mass", "velocities", "flows")}
    state["last_report"] = report
    encoded = json.dumps(state, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()
    return {"case": case, "variant": variant, "batches": batches, "advances": batches * BATCH_STEPS,
            "wall_seconds": wall, "cpu_seconds": cpu, "native_substeps": substeps, "unstable_cell_steps": unstable,
            "final_state_sha256": hashlib.sha256(encoded).hexdigest(),
            "binary_sha256": hashlib.sha256(Path(fdmr_py.__file__).read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", choices=CASES)
    parser.add_argument("--variant", choices=VARIANTS)
    parser.add_argument("--batches", type=int, default=1)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(sample(args.worker, args.variant, args.batches)))
        return
    assert args.baseline and args.candidate and args.output
    result = {"classification": "Warmed public advance API runtime; Python conversion/loop included, initialization/reset/state extraction/I/O excluded",
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "platform": platform.platform(), "python": sys.version, "calibration": [], "samples": [], "summary": []}

    def run(case, variant, batches):
        env = dict(os.environ, PYTHONPATH=str(args.baseline if variant == "untouched" else args.candidate),
                   OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
        command = [sys.executable, str(Path(__file__).resolve()), "--worker", case, "--variant", variant, "--batches", str(batches)]
        completed = subprocess.run(command, env=env, capture_output=True, text=True, timeout=120)
        if completed.returncode:
            raise RuntimeError(completed.stderr)
        return json.loads(completed.stdout)

    for case in CASES:
        batches = 1
        while True:
            trial = run(case, "untouched", batches)
            result["calibration"].append(trial)
            if min(trial["wall_seconds"], trial["cpu_seconds"]) >= 1.:
                break
            batches *= 2
            if batches > 16384:
                raise RuntimeError("bounded minimum-duration calibration failed")
        # Six balanced permutations: each variant occupies every position twice.
        for repetition, order in enumerate(itertools.permutations(VARIANTS)):
            for position, variant in enumerate(order):
                row = run(case, variant, batches)
                row.update(repetition=repetition, position=position)
                result["samples"].append(row)
        rows = [r for r in result["samples"] if r["case"] == case]
        reference = {r["final_state_sha256"] for r in rows if r["variant"] == "untouched"}
        defaults = {r["final_state_sha256"] for r in rows if r["variant"] == "candidate_default"}
        assert len(reference) == 1 and reference == defaults, "default state differs"
        assert all(min(r["cpu_seconds"], r["wall_seconds"]) >= .5 for r in rows), "timing interval too short"
        base = {kind: statistics.median(r[kind] for r in rows if r["variant"] == "untouched") for kind in ("wall_seconds", "cpu_seconds")}
        for variant in VARIANTS:
            subset = [r for r in rows if r["variant"] == variant]
            summary = {"case": case, "variant": variant, "advances_per_sample": batches * BATCH_STEPS,
                       "default_state_bitwise_hash_equal": reference == defaults}
            for kind in base:
                values = [r[kind] for r in subset]
                summary[kind] = {"min": min(values), "median": statistics.median(values), "max": max(values),
                                 "median_ratio_to_untouched": statistics.median(values) / base[kind]}
            result["summary"].append(summary)
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"samples": len(result["samples"]), "summary": result["summary"]}, indent=2))


if __name__ == "__main__":
    main()
