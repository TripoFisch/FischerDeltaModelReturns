"""Temporary offline Cargo driver and audit of the native transport outcomes."""

import hashlib
import json
import os
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(os.environ["ROOT"])
WORK = Path(os.environ["ST"])
assert WORK.name == "berms"
DEPS = ["fdmr-compute", "fdmr-format", "fdmr-math"]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(config):
    # Build in a dedicated target directory with no modification to the workspace.
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        d = Path(temp)
        template = '[package]\nname="bridge-transport"\nversion="0.0.0"\nedition="2021"\n[workspace]\n[dependencies]\n'
        for k in DEPS[:2]:
            template += f"{k} = {{ path = {json.dumps(str(ROOT / 'crates' / k))} }}\n"
        (d / "Cargo.toml").write_text(template)
        (d / "src").mkdir()
        (d / "src" / "main.rs").write_bytes(Path("track.rs").read_bytes())
        result = subprocess.run(
            [
                "cargo",
                "run",
                "--offline",
                "--release",
                "--jobs",
                "1",
                "--target-dir",
                str(d / "compiled"),
            ],
            cwd=d,
            check=False,
            capture_output=True,
            input=config,
            text=True,
        )
        if result.returncode:
            print(result.stderr[-2500:])
            result.check_returncode()
        return result.stdout


def compare(raw):
    mixed = defaultdict(dict)
    travel = defaultdict(list)
    for ln in raw.splitlines():
        kind, i, _length, mid, mode, *vals = ln.split()
        if kind == "mixed":
            seed, a, b = vals
            mixed[i, mid, seed][mode] = [int(a) / 4096, int(b) / 4096]
        else:
            assert kind == "travel"
            (
                dt,
                speed,
                turn,
                horizon,
                actual,
                dest,
                arrival,
                transferred,
                remaining,
                ok,
            ) = vals
            travel[mode].append(
                {
                    "id": i,
                    "step": float(dt),
                    "speed": float(speed),
                    "reversal": turn == "true",
                    "node": float(mid),
                    "time_s": float(actual),
                    "target_s": float(horizon),
                    "expected": dest,
                    "receiving": arrival,
                    "mass_received": float(transferred),
                    "mass_remaining": float(remaining),
                    "ok": ok == "true",
                }
            )
    tests = {}
    for mode, data in travel.items():
        failures = [v for v in data if not v["ok"]]
        valid = [v for v in data if v["receiving"] == v["expected"]]
        error = [abs(v["target_s"] - v["time_s"]) for v in valid]
        tests[mode] = {
            "trials": len(data),
            "wrong_or_missing": len(data) - len(valid),
            "failures": len(failures),
            "examples": failures[:2],
            "worst_abs_s_on_correct_path": max(error, default=None),
            "max_balance_error": max(
                abs(v["mass_remaining"] + v["mass_received"] - 1.0) for v in data
            ),
        }
    contrast = {}
    for mode in ("parent", "child", "junction", "endpoint"):
        gap = max(
            abs(v[mode][j] - v["parent"][j]) for j in range(2) for v in mixed.values()
        )
        summary = []
        for j in range(2):
            values = [v[mode][j] for v in mixed.values()]
            summary.append([min(values), sum(values) / len(values), max(values)])
        contrast[mode] = {
            "cases": len(mixed),
            "max_error": gap,
            "penetration_ranges": summary,
            "ok": gap <= 0.02,
        }
    return {"transit": tests, "slack": contrast}


def main():
    from read_gate_plot import lock, read, write

    key = lock("tracker")
    table = read("chainage")["grids"]["original"]["bridges"]
    routes = read("bridge")["reciprocal_across_meshes"]
    items = []
    for k in routes:
        r = table[str(k)]
        assert r["supported"]
        for mid in (1 / 3, 0.5, 2 / 3):
            items.append(f"{k} {r['cases']['projected']['transport_m']} {mid}")
    params = "\n".join(items) + "\n"
    raw = run(params)
    target = WORK / "lab" / "transits.txt"
    with target.open("x") as f:
        f.write(raw)
    report = compare(raw)
    report.update(
        lock=key,
        parameters=items,
        private=digest(target),
        rustc=subprocess.check_output(["rustc", "--version"], text=True).strip(),
        crates={k: digest(ROOT / "crates" / k / "Cargo.toml") for k in DEPS},
    )
    write("tracker", report)
    print(
        {
            k: (v["failures"], v["wrong_or_missing"])
            for k, v in report["transit"].items()
        }
    )
    print({k: v["max_error"] for k, v in report["slack"].items()})


if __name__ == "__main__":
    main()
