"""Seal meter-only controls before the independent historical model step."""

import os
import sys
from pathlib import Path

import flushing
import numpy as np
import resilience
from envelope import predict
from partition import fading
from paths import EARLY
from port import design, fit
from sky import bodies, matrix

from launches import DATES, FORM, ROOT, TRACE, VAL, content, read, save

CUTS = {"nominal": 0, "strict": 1, "six": 24, "day": 96}


def guard(mode, archive):
    # Deny original observations, reference scores and warm-state inputs.
    allow = {FORM / (c + "-train.npz") for c in DATES}
    allow.add(Path("launches.json").resolve())
    if mode != "meter":
        allow |= {FORM / (c + "-field.npz") for c in DATES}
        allow |= {
            ROOT / "input" / "extract.zip",
            EARLY / "aligned-locations.csv",
            EARLY / "aligned-edges.csv",
            Path("meter.json").resolve(),
        }

    def check(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes)):
            return
        path = Path(os.fsdecode(args[0])).resolve()
        if path in allow or path.is_relative_to(TRACE):
            return
        if path.is_relative_to(ROOT):
            if path == Path(mode + ".json").resolve() and str(args[1]).startswith("w"):
                return
            raise PermissionError("outside staged computation")

    sys.addaudithook(check)
    tests = [VAL / "bay_franks_20261228" / (c + "-observed.npz") for c in DATES]
    tests.extend(ROOT / "hypothesis" / c / (c + "-truth.npz") for c in DATES)
    if mode == "meter":
        tests.extend(FORM / (c + "-field.npz") for c in DATES)
    for path in tests:
        try:
            with path.open("rb"):
                pass
        except PermissionError as e:
            assert str(e) == "outside staged computation"
        else:
            raise AssertionError("guard failed")
    assert archive["receipts"].keys() == set(DATES)
    return len(tests)


def history(c, receipt, lag):
    with np.load(FORM / (c + "-train.npz")) as z:
        assert content(dict(z)) == receipt["train"]
        stop = len(z["t"]) - lag
        t, y = z["t"][:stop], z["y"][:stop]
    assert t[-1] == receipt["issue"] - 900 * lag
    future = receipt["issue"] + 900 * np.arange(1, 1 + receipt["n"])
    assert future.min() > t[-1] and np.all(np.diff(t) == 900)
    return t, y, future


def load_base(c, r):
    with np.load(FORM / (c + "-field.npz")) as z:
        assert content(dict(z)) == r["field"]
        return z["base"]


def local(t, y, future):
    stamps = np.r_[t, future]
    a, b, _ = bodies(stamps / 60.0)
    X = matrix([*a, *b])
    Z = design((stamps - t[0]) / 3600.0)
    arms = {
        k: np.full((len(future), 43), np.nan)
        for k in ("exact", "recent", "point", "mean25")
    }
    arms["exact"][:] = y[-1]
    age = []
    fitmask = []
    for j, u in enumerate(y.T):
        kept = np.flatnonzero(np.isfinite(u))
        minutes = int((t[-1] - t[kept[-1]]) / 60) if len(kept) else None
        age.append(minutes)
        if minutes is not None and minutes <= 180:
            arms["recent"][:, j] = u[kept[-1]]
        initial = fit(t, X, Z, u)
        fitmask.append(initial is not None)
        if initial is None:
            continue
        arms["point"][:, j] = predict(t, future, u)["tied_agreed"]
        arms["mean25"][:, j] = initial["day"]
    return arms, {"eligible": fitmask, "age_minutes": age}


def hydraulic(t, y, target, base, eligible):
    # The earlier scripts keep these two clock vectors as module attributes.
    # Limit them to actual hydraulic support, including the shorter November case.
    hours = np.arange(1, len(target) + 1) / 4.0
    flushing.H = hours
    resilience.H = hours
    resilience.TARGET = hours * 3600.0
    fields, info = resilience.challenge(t, y, base)
    assert info["eligible"] == eligible
    fields["base"] = base
    fields["steady"] = np.maximum(0.0, base + fading(y, base)[0])
    if t[-1] + 900 == target[0]:
        exact, meta = flushing.apply(t, y, eligible, base)
        np.testing.assert_allclose(fields["main"], exact["internal_head"], atol=1.0e-6)
        np.testing.assert_allclose(fields["flat"], exact["control_head"], atol=1.0e-6)
        fields["half"] = exact["control"]
        fields["interior"] = exact["internal"]
        info["travel"] = meta["inside"]
    keep = {"main", "base", "steady", "fade", "flat", "signal", "half", "interior"}
    out = {k: v for k, v in fields.items() if k in keep}
    for x in out.values():
        assert x.shape == base.shape and np.isfinite(x).all() and x.min() >= 0
    return out, info


def sealed(mode, c, cut, v):
    with np.load(TRACE / (mode + "-" + c + "-" + cut + ".npz")) as z:
        p = dict(z)
    assert content(p) == v["predictions"]
    return p


def generate(mode):
    assert mode in ("meter", "hydro")
    archive = read("launches.json")
    attempts = guard(mode, archive)
    earlier = read("meter.json") if mode == "hydro" else None
    out = {}
    for c in DATES:
        receipt = archive["receipts"][c]
        out[c] = {}
        for cut, lag in CUTS.items():
            t, y, future = history(c, receipt, lag)
            before = content({"t": t, "y": y})
            if mode == "meter":
                values, metadata = local(t, y, future)
            else:
                prior = earlier["cases"][c][cut]
                assert prior["train"] == before
                values, metadata = hydraulic(
                    t, y, future, load_base(c, receipt), prior["metadata"]["eligible"]
                )
            values["clock"] = future
            np.savez(TRACE / (mode + "-" + c + "-" + cut + ".npz"), **values)
            out[c][cut] = {
                "train": before,
                "end": int(t[-1]),
                "predictions": content(values),
                "metadata": metadata,
            }
    save(mode, {"cases": out, "denied": attempts})


if __name__ == "__main__":
    generate(sys.argv[1])
