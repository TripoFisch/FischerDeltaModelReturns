"""All previously tested partitions and refusal cases against the stored independent truth."""

import json, math, hashlib
from dataclasses import replace
from pathlib import Path
from continuous import integrate
from matrix import CONFIG, support
from local_event import Uniform
from trajectories import inflow
import fdmr_py

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TR = HERE.parent / "hope216_pooltransfer_20261230"
PARTS = (1, 2, 8)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, record):
    path = HERE / name
    data = json.dumps(record, indent=1, sort_keys=True, allow_nan=False) + "\n"
    if path.exists():
        assert path.read_text() == data
    else:
        with path.open("x") as f:
            f.write(data)


def pinned():
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert (
        sha(HERE / "plan.json")
        == "228415814db19c3211563fd6b38182bb5320c5eb61ebdd9bf35af6c7ad4c6a45"
    )
    for k, v in json.loads((HERE / "plan.json").read_bytes())["inputs"].items():
        assert sha(ROOT / k) == v, k


def negative():
    p = CONFIG["asymmetric"]
    h = 0.02
    c = support(p)
    old = inflow(Uniform(p), p.boundary, h)
    cases = {
        "unknown": (p, None, h, old),
        "missing": (p, replace(c, levels=()), h, old),
        "not certified": (p, replace(c, prescribed_and_fixed=False), h, old),
        "unequal": (p, replace(c, levels=(0.0, 0.01)), h, old),
        "changing between equal samples": (
            p,
            replace(c, levels=(0.0, 0.01, 0.0)),
            h,
            old,
        ),
        "dynamic": (p, replace(c, isolated_storage=False), h, old),
        "operation": (p, replace(c, fixed_operation=False), h, old),
        "external": (p, replace(c, other_forcing_absent=False), h, old),
        "kinetic": (p, replace(c, no_velocity_head=False), h, old),
        "closed": (replace(p, device=p.device[:-1] + (0.0,)), c, h, old),
        "moving across crest": (
            replace(p, device=p.device[:2] + (0.01,) + p.device[3:]),
            c,
            h,
            old,
        ),
        "capped": (replace(p, device=p.device[:3] + (2.0,) + p.device[4:]), c, h, old),
        "pipe": (replace(p, device=(1,) + p.device[1:]), c, h, old),
        "wrong direction": (p, c, h, -old),
        "rest mismatch": (p, c, 0.0, old),
        "incoming magnitude": (p, c, h, 0.75 * old),
        "bad level": (p, c, math.nan, old),
        "no opening": (replace(p, device=()), c, h, old),
        "no storage": (replace(p, area=0.0), c, h, old),
    }
    return {name: integrate(*v, 300.0) for name, v in cases.items()}


def run_one(row, n):
    # Only geometry, signed starting head and interval length enter the candidate.
    p = CONFIG[row["case"]]
    h0 = row["head0"]
    total = row["dt"]
    h = h0
    q = inflow(Uniform(p), p.boundary, h)
    volumes = []
    elapsed = []
    arrival = None
    for _ in range(n):
        v = integrate(p, support(p), h, q, total / n)
        assert v["status"] == "valid"
        if arrival is None:
            arrival = v["arrival"]
        h = v["head"]
        q = v["inflow"]
        volumes.append(v["net"])
        elapsed.append(v["elapsed"])
    net = math.fsum(volumes)
    return dict(
        head=h - row["head"],
        flow=q - row["flow"],
        water=net - row["volume"],
        budget=net - p.area * (h - h0),
        arrival=arrival - row["arrival"],
        duration=math.fsum(elapsed) - min(row["arrival"], total),
        net=net,
    )


def run():
    pinned()
    prior = json.loads((TR / "matrix.json").read_bytes())
    rejected = negative()
    assert rejected == prior["negative"] and len(rejected) == 19
    for k, h, q, q2 in prior["native"]:
        p = CONFIG[k]
        native = -fdmr_py.gate_device_flow(p.device, p.boundary + h, p.boundary)
        assert native == q and abs(q - q2) < 1.0e-10
    records = []
    for index, row in enumerate(prior["rows"]):
        runs = [run_one(row, n) for n in PARTS]
        records.append(dict(source_row=index, case=row["case"], parts=runs))
    assert len(records) == 207
    result = dict(
        rows=records,
        parts=list(PARTS),
        negative=rejected,
        source=sha(TR / "matrix.json"),
        native_count=len(prior["native"]),
    )
    save("paths.json", result)
    return result, prior


if __name__ == "__main__":
    run()
