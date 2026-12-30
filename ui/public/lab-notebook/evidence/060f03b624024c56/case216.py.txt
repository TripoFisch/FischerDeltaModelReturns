"""Read only the already-opened prescribed BEN case, verify all six reported stops."""

from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib, json
import numpy as np
import fdmr_py
from fdmr_plugins.dsm2 import breach, driver, operate
from fdmr_plugins.flooded.ground import region_pools
from fdmr_runner.delta import tidal_pools

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAGE = ROOT / "tools/validation/flooded_ground/stage_ben.json"
PRIOR = HERE.parent / "pool_precision_transition_20261230" / "precision.json"
BEGIN = datetime(2025, 1, 20, 8, tzinfo=UTC).timestamp()
THETA = 0.6


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def save(item, name):
    path = HERE / name
    text = json.dumps(item, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if path.exists():
        assert text == path.read_text(), path
    else:
        with path.open("x") as dst:
            dst.write(text)


def pinned():
    if not __debug__:
        raise RuntimeError("Assertions required")
    plan = HERE / "plan.json"
    assert (
        sha(plan) == "664f38c3beb35682f63f7273680c7900b3cc3fc1ce5db64742ef25b8fa26b58f"
    )
    for name, digest in json.loads(plan.read_bytes())["inputs"].items():
        assert sha(ROOT / name) == digest, name


def geometry():
    """Match the operated reader and the previous isolated pool test without importing imagery."""
    region = ROOT / "regions/sf-bay-delta"
    (p,), _ = tidal_pools(region_pools(region), region)
    with TemporaryDirectory() as directory:
        root = Path(directory)
        f = root / "hydro.inp"
        f.write_text("GRID\nEND\n\nINITIAL_CONDITION\nEND\n\nOPERATION\nEND\n")
        breach.add_pools(root, [f.name], [p])
        cfg = driver.read(f)
        rows = cfg.rows("RESERVOIR_VOL")
        levels = [float(r["ELEV"]) * breach.FT for r in rows]
        areas = [
            max(float(r["AREA"]) * breach.ACRE, driver.MIN_BASIN_AREA) for r in rows
        ]
        gates = driver.gate_tables(cfg).gates
        devs = [operate._device_specs(g) for g in gates]
        assert [g.node for g in gates] == [258, 260, 449]
        assert list(map(len, devs)) == [3, 3, 2]
        assert all(b > a for a, b in zip(levels, levels[1:]))
        assert min(areas) > 0
        return levels, areas, devs


def solver(geom, stage, dt, tol, z0, prior=None):
    levels, areas, devs = geom
    spec = []
    settings = []
    for j, devices in enumerate(devs):
        spec.append((0, j, devices, len(settings)))
        settings.append(1.0)
        for d in devices:
            settings.extend(d[1:])
    n = len(stage)
    pool = ((levels, areas), [(i, 0.0, 0.0, -1, []) for i in range(3)], -1)
    v0 = [z0] + [0.0] * 11 if prior is None else prior
    return fdmr_py.SaintVenant(
        3,
        [],
        [pool],
        [],
        [],
        ([z0] * 3, [], [v0]),
        dt,
        n,
        THETA,
        tol,
        [(i, stage) for i in range(3)],
        [],
        [(0, j, [s] * n) for j, s in enumerate(settings)],
        pool_gates=spec,
    )


def replay(geom):
    data = json.loads(STAGE.read_bytes())
    assert data["station"] == "BEN"
    times, water = np.array(data["values"]).T
    assert np.all(np.diff(times) > 0)
    z0 = float(np.interp(BEGIN, times, water))
    runs = []
    for case in json.loads(PRIOR.read_bytes())["runs"]:
        if case["closed"] is not None or "failure" not in case:
            continue
        dt = case["dt"]
        tol = case["tol"]
        n = int((datetime.fromisoformat(case["when"]).timestamp() - BEGIN) / dt)
        assert n == int(case["failure"].split(":")[0].split()[1]) + 1
        stage = np.interp(BEGIN + dt * np.arange(1, n + 1), times, water).tolist()
        assert stage[-1] == stage[-2] == case["neighbors"][1]
        solver0 = solver(geom, stage, dt, tol, z0)
        counts = 0
        for j in range(n - 1):
            counts += solver0.step([], []) - 1
        state = solver0.elements()
        assert len(state) == 13
        assert (
            state[0] == case["prior_level"]
            and state[1:4] == case["prior_flows"]
            and state[-1] == case["prior_volume"]
        )
        try:
            solver0.step([], [])
        except ValueError as exc:
            assert str(exc) == case["failure"], str(exc)
            error = str(exc).split(": ", 1)[1]
        else:
            raise AssertionError("Did not reproduce the prior stop")
        last = solver0.elements()
        # One independent restart isolates the plateau interval.
        one = solver(geom, [stage[-1]], dt, tol, stage[-2], state[:-1])
        try:
            one.step([], [])
        except ValueError as exc:
            assert str(exc) == "step 0: " + error
        else:
            raise AssertionError("One-step restart unexpectedly succeeded")
        assert last == one.elements()
        rec = dict(
            dt=dt,
            tol=tol,
            time=case["when"],
            error=error,
            prior=state,
            failed_iterate=last,
            boundary=stage[-1],
            previous_extra_steps=counts,
        )
        runs.append(rec)
        print(
            dt,
            tol,
            counts,
            stage[-1],
            state[0] - stage[-1],
            state[4:7],
            last[0] - stage[-1],
            error,
        )
    assert len(runs) == 6
    return runs


def run():
    pinned()
    geom = geometry()
    print("area support", len(geom[0]), min(geom[0]), max(geom[0]))
    print(geom[2])
    runs = replay(geom)
    identity = hashlib.sha256(json.dumps(geom).encode()).hexdigest()
    binaries = list(Path(fdmr_py.__file__).parent.glob("fdmr_py*.so"))
    assert len(binaries) == 1
    save(
        dict(
            geometry_hash=identity,
            devices=geom[2],
            runs=runs,
            native=sha(binaries[0]),
            theta=THETA,
        ),
        "states.json",
    )


if __name__ == "__main__":
    run()
