"""Separate the sampled return time and the carrier's own handoff clock."""

from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from mouth_grid import LAB, array, digest, freeze, read, save
from native import driver
from regional import provided, run


def source():
    src = driver()
    edits = {
        "for dt in [300., 60., 15.]": "for dt in [300., 60., 15., -300., 30., 5.]",
        "let mut destination = -1;": "let mut destination = -1; let mut returned = (0.,0.);",
        "elapsed = (elapsed + self.dt).min(limit);": "elapsed = if elapsed == 0. && self.dt < 0. { first + 0.01 } else { (elapsed + self.dt.abs()).min(limit) };",
        "let pt = (*x, *y);": "let pt = (*x, *y); returned = pt;",
        "let received = net.borrow().balance().released;": Path(
            "handoff.inc"
        ).read_text()
        + "\n let received = net.borrow().balance().released;",
    }
    for old, new in edits.items():
        assert src.count(old) == 1
        src = src.replace(old, new)
    return src


def check_motion(meta, z, k, expected, xy, at, hand):
    path = meta["routes"][k]
    destination = [p for p in path["ends"] if p["index"] == expected]
    (port,) = destination
    f = port["stored"]
    target = port["point"]
    speed = 0.25 * min(p["stored"]["section"] for p in path["ends"]) / f["section"]
    tri = z["tri"][f["cell"]]
    grid = np.round(np.column_stack((z["x"], z["y"])), 1)
    weights = np.linalg.solve(np.vstack((grid[tri].T, np.ones(3))), np.r_[xy, 1.0])
    norm = -np.array(f["normal"])
    distance = (xy - target) @ norm
    across = np.linalg.norm(xy - target - norm * distance)
    predicted = at - distance / speed
    inside = bool(min(weights) >= -1.0e-8)
    return {
        "off_normal_m": float(across),
        "in_launch_triangle": inside,
        "elapsed_estimate": float(predicted),
        "solver_delta_s": float(predicted - hand),
        "consistent": bool(
            across <= 1.0e-4 and inside and abs(predicted - hand) < 0.01
        ),
    }


def report(text, meta, z):
    original = read("roundtrip")
    lookup = {
        (a["id"], a["mode"], a["from"], a["back"], a["turn"], a["step"]): a
        for a in original["trials"]
    }
    counts = 0
    result = []
    for line in text.splitlines():
        (
            hand,
            x,
            y,
            k,
            mode,
            start,
            back,
            turn,
            dt,
            first,
            entered,
            target,
            actual,
            expected,
            dest,
            offset,
            net,
            mesh,
            residual,
        ) = line.split()
        back = back == "true"
        turn = turn == "true"
        dt = float(dt)
        stamp = "entry" if dt < 0 else str(int(dt))
        first, entered, target, actual, hand, net, mesh, residual, offset = map(
            float, (first, entered, target, actual, hand, net, mesh, residual, offset)
        )
        token = (k, mode, int(start), back, turn, dt)
        if token in lookup:
            old = lookup[token]
            assert (
                old["first_entry"],
                old["observed_return"],
                old["mass_residual"],
                old["offset_after_m"],
            ) == (entered, actual, residual, offset)
            counts += 1
        if mode == "closed":
            continue
        ok = (
            int(expected) == int(dest)
            and net == 1.0
            and mesh == 2.0
            and residual < 1.0e-9
            and actual >= hand > entered > 0
        )
        gap = actual - target
        solver = hand - target
        row = {
            "id": k,
            "mode": mode,
            "from": int(start),
            "back": back,
            "turn": turn,
            "clock": stamp,
            "path_mass": ok,
            "gap_s": gap,
            "solver_s": solver,
            "approach_delay_s": entered - first,
            "observed_s": actual,
            "solver_event_s": hand,
            "displacement_m": offset,
            "physical_gate": bool(ok and abs(gap) <= abs(dt) + 60.0),
            "minute_gate": bool(ok and abs(gap) < 60.0),
        }
        if ok and not turn:
            row["independent"] = check_motion(
                meta, z, k, int(expected), np.array([float(x), float(y)]), actual, hand
            )
        result.append(row)
    assert counts == 156 and len(result) == 288
    return result


def summary(samples):
    result = {}
    for label in ("300", "60", "15", "entry", "30", "5"):
        group = [r for r in samples if r["clock"] == label]
        backed = [r for r in group if r["back"] and "independent" in r]
        forward = [r for r in group if not r["back"] and "independent" in r]
        status = {
            "n": len(group),
            "routed": sum(v["path_mass"] for v in group),
            "passes": sum(v["physical_gate"] for v in group),
            "within_minute": sum(v["minute_gate"] for v in group),
        }
        for direction, cases in (("forward", forward), ("backward", backed)):
            status[direction] = {
                "steady": len(cases),
                "consistent": sum(v["independent"]["consistent"] for v in cases),
                "max_discrepancy": max(
                    (abs(v["independent"]["solver_delta_s"]) for v in cases),
                    default=None,
                ),
            }
        for turning in (True, False):
            a = [r for r in group if r["turn"] == turning]
            status["turn" if turning else "steady"] = {
                k: np.quantile([r[k] for r in a], [0, 0.5, 1]).tolist()
                for k in ("gap_s", "solver_s", "approach_delay_s", "displacement_m")
            }
        result[label] = status
        print(
            label,
            status["routed"],
            status["passes"],
            status["within_minute"],
            [round(t, 1) for t in status["steady"]["gap_s"]],
            status["forward"]["consistent"],
            status["backward"]["consistent"],
        )
    return result


def main():
    key = freeze("arrival")
    meta = read("interfaces")["meshes"]["original"]
    inputs, _ = provided(meta)
    src = source()
    with TemporaryDirectory(dir=LAB) as tmp, chdir(tmp):
        Path("regional.rs").write_text(src)
        table = run(inputs)
    path = LAB / "events.tsv"
    with path.open("x") as dst:
        dst.write(table)
    z = array("interface_original", meta["private"])
    rows = report(table, meta, z)
    save(
        "arrival",
        {
            "identity": key,
            "private": digest(path),
            "summary": summary(rows),
            "trials": rows,
        },
    )


if __name__ == "__main__":
    main()
