"""Temporary offline Cargo driver and audit of the native transport outcomes."""

import hashlib
import io
import json
import os
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from mouth_grid import LAB, ROUTES, array, freeze, read, save

ROOT = Path(os.environ["ROOT"])
WORK = Path(os.environ["ST"])
assert WORK.name == "passage"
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
        (d / "src" / "main.rs").write_bytes(Path("regional.rs").read_bytes())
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


def provided(meta):
    z = array("interface_original", meta["private"])
    n = np.column_stack(
        (np.round(z["x"], 1), np.round(z["y"], 1), np.round(z["depth"], 2))
    )
    xy = n[:, :2]
    data = io.StringIO()
    for body, fmt in (
        (n, "%.12g"),
        (z["tri"], "%d"),
        (z["sea"], "%d"),
        (z["join"], "%d"),
        (z["cc"], "%.12g"),
    ):
        print(len(body), file=data)
        np.savetxt(data, body, fmt=fmt)
    print(len(ROUTES), file=data)
    support = {}
    for k in ROUTES:
        route = meta["routes"][k]
        print(k, route["chain"]["transport_m"], file=data)
        centers = np.array([p["point"] for p in route["ends"]])
        support[k] = []
        for j, port in enumerate(route["ends"]):
            side = port["stored"]
            tri = z["tri"][side["cell"]]
            pt = xy[tri]
            closest = np.argmin(
                np.linalg.norm(pt[:, None] - centers[None, :], axis=2), axis=1
            )
            check = bool((closest == j).all())
            support[k].append(check)
            assert np.all(z["cc"][port["index"]] == centers[j])
            assert side["inside"] and side["wet"] and check
            print(
                port["index"],
                *side["normal"],
                side["section"],
                side["setback"],
                side["cell"],
                file=data,
            )
    return data.getvalue(), support


def parse(text):
    trials = []
    for line in text.splitlines():
        (
            id_,
            mode,
            start,
            back,
            reverse,
            dt,
            first,
            entered,
            target,
            actual,
            exit_id,
            dest,
            moved,
            net,
            mesh,
            residual,
        ) = line.split()
        dt = float(dt)
        expected = float(target)
        real = float(actual)
        through = mode != "closed"
        ok_mass = (
            float(residual) <= 1.0e-9
            and float(net) == int(through)
            and float(mesh) == 1 + int(through)
        )
        if through:
            gap = real - expected
            right = (
                int(exit_id) == int(dest)
                and float(entered) > 0
                and real > float(entered)
            )
            timing = right and abs(gap) <= dt + 60.0
        else:
            right = int(dest) < 0 and float(entered) < 0 and real < 0
            gap = None
            timing = right
        trials.append(
            {
                "id": id_,
                "mode": mode,
                "from": int(start),
                "back": back == "true",
                "turn": reverse == "true",
                "step": dt,
                "reference_entry": float(first),
                "first_entry": float(entered),
                "expected_return": expected if through else None,
                "observed_return": real,
                "gap_s": gap,
                "expected_post": int(exit_id) if through else None,
                "observed_post": int(dest),
                "offset_after_m": float(moved),
                "net_received": float(net),
                "bay_received": float(mesh),
                "mass_residual": float(residual),
                "ok_mass": ok_mass,
                "ok_route": right,
                "ok_time": timing,
                "ok": right and ok_mass and timing,
            }
        )
    assert len(trials) == 156
    return trials


def summarize(rows):
    good = [r for r in rows if r["ok_route"]]
    return {
        "count": len(rows),
        "success": sum(r["ok"] for r in rows),
        "correct_route": len(good),
        "ok_mass": sum(r["ok_mass"] for r in rows),
        "worst_mass": max(r["mass_residual"] for r in rows),
        "range_delay_s": np.quantile([r["gap_s"] for r in good], [0, 0.5, 1]).tolist()
        if good and good[0]["gap_s"] is not None
        else [],
        "max_offset_m": max((r["offset_after_m"] for r in good), default=None),
    }


def main():
    token = freeze("roundtrip")
    meta = read("interfaces")["meshes"]["original"]
    supplied, support = provided(meta)
    text = run(supplied)
    p = LAB / "regional.tsv"
    with p.open("x") as output:
        output.write(text)
    trials = parse(text)
    bins = {}
    for mode in ("closed", "junction", "cut"):
        subset = [r for r in trials if r["mode"] == mode]
        bins[mode] = summarize(subset)
        print(mode, bins[mode])
        if mode == "closed":
            continue
        for dt in (15, 60, 300):
            for turn in (True, False):
                r = [v for v in subset if v["step"] == dt and v["turn"] == turn]
                bins[f"{mode}_{dt}_{'turn' if turn else 'steady'}"] = summarize(r)
    crates = {
        p.relative_to(ROOT).as_posix(): digest(p)
        for k in DEPS
        for p in sorted((ROOT / "crates" / k).rglob("*.rs"))
        if "target" not in p.parts
    }
    save(
        "roundtrip",
        {
            "identity": token,
            "trials": trials,
            "bins": bins,
            "support": support,
            "private": digest(p),
            "inputs": hashlib.sha256(supplied.encode()).hexdigest(),
            "crates": crates,
            "toolchain": subprocess.check_output(
                ["rustc", "--version"], text=True
            ).strip(),
        },
    )


if __name__ == "__main__":
    main()
