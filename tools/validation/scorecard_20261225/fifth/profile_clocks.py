"""Rebuild station coverage from snapshots alone. No model result enters the mask."""

import hashlib

import bay_data
import numpy as np
from external import inputs
from rotterdam import DT, LEK, MOUTH, gauge, interpolate
from support import save, utc
from verify_fifth import BAY, NEW_BAY, NEW_NL, NL


def record(t, values, keys):
    joint = np.isfinite(values).all(axis=1)
    stats = {}
    for k, obs in zip(
        (*keys, "gradient"), (*values.T, values[:, -1] - values[:, 0]), strict=True
    ):
        ok = np.isfinite(obs)
        stats[k] = {
            "n": int(ok.sum()),
            "observed": float(obs[ok].mean()),
            "times_sha256": hashlib.sha256(
                np.asarray(t[ok], dtype="<i8").tobytes()
            ).hexdigest(),
        }
    return {
        "first": utc(t[0]),
        "last": utc(t[-1]),
        "slots": len(t),
        "complete": int(joint.sum()),
        "stations": stats,
    }


def records():
    dutch = {}
    bay = {}
    with inputs():
        for p in NL + NEW_NL + ("june",):
            t = gauge(p, MOUTH)[0][0] + np.arange(289, 1441) * DT
            obs = np.column_stack(
                [interpolate(gauge(p, LEK, z), t, 600) for z in (-250, -500, -700)]
            )
            dutch[p] = record(t, obs, ("upper", "middle", "lower"))
        for p in BAY + NEW_BAY:
            t = bay_data.clock(p)[bay_data.SPIN :]
            obs = bay_data.observations(p)[bay_data.SPIN :]
            bay[p] = record(t, obs, ("upper", "lower"))
            if p == "flood":
                bay["late_flood"] = record(t[-480:], obs[-480:], ("upper", "lower"))
    return {"rotterdam": dutch, "benicia": bay}


if __name__ == "__main__":
    save("profiles", records())
