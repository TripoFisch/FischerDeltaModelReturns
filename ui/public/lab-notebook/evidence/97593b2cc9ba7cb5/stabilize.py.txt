"""Numerical conditioning and pressure-resistance alternatives, original grid."""

from time import perf_counter
from unittest.mock import patch

import numpy as np

import withheld
from affine_split import check, compute, describe
from smooth_graph import METHODS
from stream_trial import corrections, pointwise
from subframe_data import WINDOW, case, read, save, weights, write_private
from triangle_flux import Domain

LAWS = ("original", "velocity", "friction", "low")


def law(d, c, label):
    # Only change the conductance of interior and open-sea edges.
    depth = d.hface[d.free]
    weight = (
        d.conductance
        * {
            "original": np.ones_like(depth),
            "velocity": depth,
            "friction": depth ** (2.0 / 3.0),
            "low": d.low[d.free] / depth,
        }[label]
    )
    with patch.object(d, "conductance", weight):
        u, port, _, balance = d.unit("geometry")
    record = {"balance": balance}
    now = perf_counter()
    solution, vertex, integrity, meta = compute(d, u, label == "original")
    record.update(solver=meta, basis_seconds=perf_counter() - now)
    if label == "original":
        g = (u, port)
    else:
        velocity, pa, _, _ = d.unit("geometry")
        g = (velocity, pa)
    fields = {
        "geometry": g,
        "fixed": (u, port),
        **{
            m: (np.ascontiguousarray(solution[:, :, i, :]), port)
            for i, m in enumerate(METHODS)
        },
    }
    del solution
    for step in (4, 16):
        _, ids, _ = weights(step)
        bounds = {}
        for clock, signals in corrections(d, c, step).items():
            magnitude = float(abs(signals).sum(axis=1).max())
            rows = {}
            for i, m in enumerate(METHODS):
                error = {k: x * magnitude for k, x in integrity[m].items()}
                passed = (
                    max(error["flux"], error["divergence"]) < 1.0e-6
                    and max(2 * error["shared_trace"], error["bank"], error["spoke"])
                    < 1.0e-7
                )
                rows[m] = {
                    "bounds": error,
                    "valid": passed,
                    "profile": pointwise(d, vertex, i, u, signals),
                }
                assert np.isfinite(list(error.values())).all()
            bounds[clock] = rows
        details = []
        prior = withheld.scores

        def scored(e, domain, previous=prior, index=ids, records=details):
            i, j = np.unravel_index(e.argmax(), e.shape)
            records.append(
                {"row": int(WINDOW[index[i]]), "cell": describe(domain, int(j))}
            )
            return previous(e, domain)

        def store(name, data, tag=label):
            return write_private("affine-" + tag + "-" + name, data)

        with (
            patch.object(withheld, "write_private", store),
            patch.object(withheld, "scores", scored),
        ):
            values = withheld.compare(d, c, step, fields)
        worst = dict(zip(values["stats"], details, strict=True))
        if label == "original":
            old = read("stream")["records"][str(step)]["paired"]["stats"]
            differences = {
                key: abs(old[key]["domain"]["rms_ms"] - v["domain"]["rms_ms"])
                for key, v in values["stats"].items()
                if key in old
            }
            values["difference_rms"] = differences
        verdicts = {}
        for m in METHODS:
            for path, forcing in (("", "primary"), ("tide_", "with_tide")):
                name = path + m
                verdicts[name] = bool(
                    bounds[forcing][m]["valid"]
                    and values["assessment"][name]["all_velocity"]
                    and not values["tide_contact"][m]["release"]
                )
        record[str(step)] = {
            "bounds": bounds,
            "performance": values,
            "witness": worst,
            "screen": verdicts,
        }
        print(
            label,
            step,
            [
                (
                    k,
                    round(values["stats"]["tide_" + k]["domain"]["max_ms"], 4),
                    bounds["with_tide"].get(k, {}).get("valid"),
                )
                for k in ("fixed", "area", "mean", "zero")
            ],
            flush=True,
        )
    return record


if __name__ == "__main__":
    z, meta, c = case("original")
    d = Domain(z, c)
    validation = check()
    print("Worst analytical test", max(x["difference"] for x in validation), flush=True)
    save(
        "resistance",
        {"synthetic": validation, "cases": {k: law(d, c, k) for k in LAWS}},
    )
