"""Recover an astronomical background change only when two earlier signals agree."""

import sys
from pathlib import Path

import numpy as np

import advection
import distortion
import river
from engine import ST, emit, layers


def target_guard(event, args):
    if (
        event == "open"
        and isinstance(args[0], str)
        and Path(args[0]).resolve().is_relative_to(ST / "target")
    ):
        raise PermissionError("target access blocked")


def adjustment(x):
    a, b = x["last"], x["before_issue"]
    return np.sign(a) * min(abs(a), abs(b)) if a * b > 0 else 0.0


def research(w, k):
    v, s, log = distortion.research(w, k)
    a, b, _ = advection.research(w, k)
    _, _, r = river.research(w, k)
    log["flow_shift"] = m = adjustment(r["flow"])
    d = 0.5 * (a["tide"][:, 0] - a["tide"][:, 1])
    u = v["local_stress"].mean(1)
    v.update(state=layers(u, d), both=layers(u + m, d), direct=v["local_stress"] + m)
    if s:
        log["salt_shift"] = j = adjustment(r["jump"])
        s.update(
            path=b["path"],
            shift=s["local_stress"] + j,
            blend=0.5 * (b["path"] + s["local_stress"] + j),
        )
    return v, s, log


if __name__ == "__main__":
    sys.addaudithook(target_guard)
    try:
        with (ST / "target" / "blocked-sentinel").open("rb"):
            pass
    except PermissionError as e:
        assert str(e) == "target access blocked"
    else:
        raise AssertionError("guard inactive")
    emit("hybrid", research)
