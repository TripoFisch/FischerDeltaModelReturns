"""Generate prelaunch tidal fields with the registered geometry and drag rules."""

import sys
from pathlib import Path
from time import monotonic
from unittest.mock import patch

import numpy as np

import prisms
import shift
from history import DIRECT, WORK, digest, frozen, modes, read, save
from simplify import active_mesh

FIXED = {
    "native": ("original", False),
    "connected": ("full", False),
    **{
        grid + suffix: (grid, conserve)
        for grid in ("cavity", "sleeve")
        for suffix, conserve in (("", False), ("v", True))
    },
}
STRESS = {
    grid + suffix: (grid, law)
    for grid in ("cavity", "sleeve")
    for suffix, law in (("m", "ellipse"), ("e", "compound"))
}
PAIRED = {key: grid + "v" for key, (grid, _) in STRESS.items()}
NAMES = tuple(FIXED) + tuple(STRESS)
EPOCHS = ("2022", "2020")


def check():
    assert not Path("signals.json").exists()
    old = read("baseline.json")
    for name, key in old["files"].items():
        if name != "mesh.py":
            assert digest(DIRECT / name) == key
    assert frozen("volume") == read("projection.json")["identity"]
    for label in ("full", "sleeve", "cavity"):
        assert read("edges-" + label + ".json")["eligible"]
    for label in ("sleeve", "cavity"):
        assert read("edges-" + label + ".json")["accepted"]
        assert read("volume-" + label + ".json")["passing"]
    save(
        "signals",
        {
            "lock": frozen("tides"),
            "analytic": shift.analytic(),
            "fixed": FIXED,
            "variable": STRESS,
            "paired": PAIRED,
            "epochs": EPOCHS,
        },
    )


def replay(epoch, value):
    original = read(DIRECT / f"trial-{epoch}-native.json")
    p = DIRECT / original["file"]
    assert digest(p) == original["sha256"]
    field = np.load(p, allow_pickle=False)
    reproduced = np.load(value["file"], allow_pickle=False)
    assert field.files == reproduced.files
    errors = {}
    for key in field.files:
        if field[key].dtype.kind in "cfi":
            diff = float(abs(field[key] - reproduced[key]).max())
            assert diff < 1.0e-9, (key, diff)
            errors[key] = diff
        else:
            np.testing.assert_array_equal(field[key], reproduced[key])
    return {"source": original["sha256"], "maximum_absolute_changes": errors}


def task(epoch, name, key):
    assert name in NAMES and epoch in EPOCHS
    output = f"trial-{epoch}-{name}"
    assert not Path(output + ".json").exists()
    assert not Path(f"{epoch}-{name}.npz").exists()
    if name != "native":
        ref = read("trial-" + epoch + "-native.json")
        assert ref["admissible"] and ref["lock"] == key and "replay" in ref
    started = monotonic()
    method = None
    if name in STRESS:
        grid, method = STRESS[name]
        conserve = True
    else:
        grid, conserve = FIXED[name]
    regular = modes.Setup(grid=grid)
    state = active_mesh(grid)
    c, edges, report = state
    depth = prisms.vector(grid) if conserve else None
    model = prisms.Projected(
        c,
        edges,
        depth,
        rotation=regular.rotation,
        speed=regular.speed,
        closed=regular.closed,
    )
    detail = {"lock": key, "conserve": conserve, "stress": method}
    if method is not None:
        closure, proposal = shift.close(model, report["sites"], epoch, name, method)
        detail["closure"] = closure
        if proposal is None:
            save(
                output,
                {
                    **detail,
                    "admissible": False,
                    "reason": "drag convergence",
                    "elapsed_s": monotonic() - started,
                },
            )
            return False

    def reusing(x, b, **params):
        assert x is c and b is edges
        assert params == {
            "rotation": regular.rotation,
            "speed": regular.speed,
            "closed": regular.closed,
        }
        return model

    with (
        patch.object(modes, "WORK", WORK),
        patch.object(modes, "native", return_value=state),
        patch.object(modes, "NativeWave", side_effect=reusing),
    ):
        entry = modes.task(name, epoch, regular)
    if entry["admissible"]:
        assert all(entry["support"].values()) and len(entry["support"]) == 10
        if name == "native":
            detail["replay"] = replay(epoch, entry)
        if entry["worst_linear_residual"] >= 1.0e-7:
            entry.update(admissible=False, reason="budget")
    value = {**entry, **detail, "elapsed_s": monotonic() - started}
    save(output, value)
    print(epoch, name, value["admissible"], round(value["elapsed_s"], 2), flush=True)
    return value["admissible"]


if __name__ == "__main__":
    lock = frozen("tides")
    if sys.argv[1:] == ["check"]:
        check()
    else:
        assert read("signals.json")["lock"] == lock
        year = sys.argv[1]
        for modelname in sys.argv[2:]:
            task(year, modelname, lock)
