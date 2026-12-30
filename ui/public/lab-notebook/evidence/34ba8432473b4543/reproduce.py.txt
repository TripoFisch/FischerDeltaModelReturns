"""Compile the actual coupled modules in scratch space and run the two protocols."""

import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = ROOT / "crates/fdmr-math/src"
BASE = "1194c3aae"
NETWORK = ("saint_venant/mod.rs", "saint_venant/flooded.rs")
FILES = NETWORK + (
    "ice.rs",
    "shallow2d.rs",
    "saint_venant/banded.rs",
    "saint_venant/gate.rs",
    "saint_venant/section.rs",
)


def edited(path, before, after):
    code = path.read_text()
    assert code.count(before) == 1, before
    path.write_text(code.replace(before, after))


def compile_case(directory, method):
    (directory / "saint_venant").mkdir(parents=True)
    for rel in FILES:
        src = SRC / rel
        dst = directory / rel
        if rel in NETWORK and method in ("original", "storage"):
            dst.write_bytes(
                subprocess.check_output(
                    ["git", "show", f"{BASE}:{src.relative_to(ROOT).as_posix()}"],
                    cwd=ROOT,
                )
            )
        else:
            dst.write_bytes(src.read_bytes())
    f = directory / NETWORK[1]
    if method == "storage":
        # Deliberately crude. The starting water is divided evenly across openings.
        edited(
            f,
            "let _ = (old, ctx);",
            "let available = self.volume(old) / (ctx.dt * self.k() as f64);",
        )
        marker = "out.residual.push(own[i] - end - g * (z(b.node) - assumed));"
        edited(
            f,
            marker,
            """let q = end + g * (z(b.node) - assumed);
            let floor = (-available - (1. - ctx.theta) * old[i]) / ctx.theta;
            if q < floor {
                out.residual.push(own[i] - floor);
                out.d_own.push((i,i,1.));
                continue;
            }
            """
            + marker,
        )
    if method == "mean":
        # Only the prediction changes. Settled discharges remain end flows.
        edited(f, "own[k + i] = base[i];", "own[k + i] = (base[i] - 0.4*own[i])/0.6;")
        edited(f, "/ PROBE_M).max(0.0);", "/ PROBE_M).max(0.0) * (0.5/0.6);")
    (directory / "driver.rs").write_bytes((HERE / "driver.rs").read_bytes())
    args = [
        "rustc",
        "--edition",
        "2021",
        "-A",
        "dead_code",
        "-A",
        "unused_imports",
        "-O",
        "driver.rs",
        "-o",
        "driver",
    ]
    subprocess.run(args, cwd=directory, check=True, timeout=100)
    return {
        p: hashlib.sha256((directory / p).read_bytes()).hexdigest()
        for p in (*FILES, "driver.rs")
    }


def run(directory, *args):
    output = subprocess.check_output(
        [str(directory / "driver"), *args], text=True, timeout=110
    )
    head, *rows = output.splitlines()
    fields = head.split()
    result = []
    for line in rows:
        bits = line.split()
        assert len(bits) >= len(fields) - 1
        row = dict(zip(fields[:5], bits[:5], strict=True))
        for k, v in zip(fields[5:-1], bits[5 : len(fields) - 1], strict=True):
            row[k] = (
                int(v)
                if k in ("dt", "planned", "steps", "iterations", "misses", "step")
                else float(v)
            )
        row["sample_m3"] = [float(v) for v in bits[len(fields) - 1 :]]
        result.append(row)
    return result


def main(out):
    out.mkdir(exist_ok=True)
    records = {}
    timing = {}
    sources = {}
    with tempfile.TemporaryDirectory() as tmp:
        for recipe in ("original", "storage", "current", "mean"):
            d = Path(tmp) / recipe
            sources[recipe] = compile_case(d, recipe)
            if recipe != "mean":
                records[recipe] = run(d)
            if recipe == "current":
                timing["current"] = run(d, "time")
                timing["implicit"] = run(d, "implicit")
            if recipe == "mean":
                timing["mean"] = run(d, "time")
    for name, data in [("balance", records), ("timing", timing), ("sources", sources)]:
        (out / (name + ".json")).write_text(
            json.dumps(data, indent=2, allow_nan=False) + "\n"
        )
        print(name, {key: len(rows) for key, rows in data.items()})


if __name__ == "__main__":
    assert __debug__
    main(Path(sys.argv[1]))
