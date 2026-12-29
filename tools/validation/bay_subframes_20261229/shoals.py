"""Paired admission and transfer of wet/dry pressure iteration."""

import gc
from contextlib import nullcontext
from time import perf_counter
from unittest.mock import patch

import numpy as np
from fdmr_plugins.fvcom import correct
from fdmr_plugins.fvcom.flux import edge_normals

from hourly import port_flow, surface
from moving_patch import PATCHES, TidePatch, TrialPressure
from subframe_data import WINDOW, case, old, save, waves, write_private


def execute(z, inputs, rows, kind):
    capture = []

    def factory(c, sea):
        solver = TrialPressure(c, sea) if kind == "wet" else TidePatch(c, sea, kind)
        capture.append(solver)
        return solver

    scope = (
        nullcontext()
        if kind == "direct"
        else patch.object(correct, "_PotentialFlow", factory)
    )
    gc.collect()
    with scope:
        t = perf_counter()
        out = correct.match_crossings(
            z, z.join.tolist(), z.sea.tolist(), z.cc, inputs, rows, rows, z.q[rows]
        )
        elapsed = perf_counter() - t
    assert np.array_equal(out["seg"], z.owner) and np.array_equal(
        out["target"], z.q[rows]
    )
    stats = {"seconds": elapsed}
    diag = []
    if kind != "direct":
        assert len(capture) == 1
        m = capture.pop()
        assert sum(m.count.values()) == len(rows)
        diag = getattr(m, "diagnostics", [])
        stats.update(
            counts=dict(m.count),
            residual=m.worst,
            tried=len(diag),
            iterations=sum(j["it"] for j in diag),
            worst_it=max((j["it"] for j in diag), default=0),
            patch_mean=float(np.mean([j.get("patch", 0) for j in diag]))
            if diag
            else None,
        )
    return out, stats, diag


def check(z, inputs, rows, ref, result):
    normal = edge_normals(z, z.join.tolist())[:, 2:]
    peaks = []
    rates = []
    for first in range(0, len(rows), 6):
        ids = rows[first : first + 6]
        got = [result["data"][int(i)] for i in ids]
        predicted = np.stack([np.column_stack([o["u"], o["v"]]) for o in got])
        h = z.depth + np.stack([inputs[i]["level"] for i in ids])
        delta = np.linalg.norm(
            predicted.astype(float) - ref[first : first + len(ids)], axis=2
        )
        peaks.extend(delta.max(axis=1))
        rates.extend(port_flow(z, normal, h, predicted))
    raw = result["after"]
    rates = np.array(rates)
    return (
        {
            "peak": float(max(peaks)),
            "native": old.residual(raw, z.q[rows]),
            "wide": old.residual(rates, z.q[rows]),
        },
        np.array(peaks),
        raw,
        rates,
    )


def dry(z, inputs, modes):
    row = next(iter(inputs))
    bad = {row: {**inputs[row], "level": -z.depth - 1.0}}
    errors = {}
    for kind in modes:
        try:
            execute(z, bad, np.array([row]), kind)
        except ValueError as err:
            errors[kind] = str(err)
    assert (
        len(errors) == len(modes)
        and len(set(errors.values())) == 1
        and "dry crossing" in errors["direct"]
    )
    return errors


def compare(name, modes, repeats=3, shallow=False):
    z, _source, c = case(name)
    keep = np.isin(c.rows, WINDOW)
    if shallow:
        keep &= np.array([(z.depth + x @ c.m).min() < 0.1 for x in c.a])
    rows = c.rows[keep]
    ref = c.ref[keep]
    inputs = dict(waves.frames(z, rows, surface(z, c, rows)))
    records = {k: [] for k in modes}
    metrics = {}
    runs = []
    archive = {"row": rows, "target": z.q[rows]}
    notes = {}
    for repeat in range(repeats):
        order = modes[repeat:] + modes[:repeat]
        runs.append(list(order))
        for k in order:
            result, stats, diag = execute(z, inputs, rows, k)
            checks, peaks, raw, wide = check(z, inputs, rows, ref, result)
            if not repeat:
                metrics[k] = checks
                archive[k + "_peak"] = peaks
                archive[k + "_native"] = raw
                archive[k + "_wide"] = wide
                if diag:
                    notes[k] = diag
            else:
                assert checks == metrics[k]
            records[k].append(stats)
            print(
                name,
                len(rows),
                repeat,
                k,
                round(stats["seconds"], 3),
                checks["peak"],
                stats.get("counts"),
                flush=True,
            )
            del result
    assert metrics["direct"]["peak"] < 1.0e-6
    for k, candidate in metrics.items():
        added = {}
        for precision in ("native", "wide"):

            def failures(x, precision=precision):
                y = archive["target"]
                return abs(archive[x + "_" + precision] - y) > (
                    0.0001 + 0.00001 * abs(y)
                )

            added[precision] = int((failures(k) & ~failures("direct")).sum())
        candidate["extra_strict"] = added
        candidate["passes"] = bool(
            candidate["peak"] <= 1.0e-6
            and not any(added.values())
            and not candidate["native"]["release"]
            and not candidate["wide"]["release"]
            and max(j.get("residual", 0.0) for j in records[k]) <= 1.0e-7
        )
    med = {
        k: float(np.median([x["seconds"] for x in items]))
        for k, items in records.items()
    }
    report = {
        "rows": len(rows),
        "order": runs,
        "metrics": metrics,
        "performance": records,
        "median": med,
        "trace": write_private("shoals-" + ("part" if shallow else name), archive),
    }
    if shallow:
        report["dry"] = dry(z, inputs, modes)
        report["details"] = notes
        valid = [k for k in PATCHES if metrics[k]["passes"]]
        report["best"] = min(valid, key=med.get) if valid else None
    else:
        winner = modes[-1]
        wins = sum(
            t["seconds"] < u["seconds"]
            for t, u in zip(records[winner], records["wet"], strict=True)
        )
        report["speed"] = med["wet"] / med[winner]
        report["wins"] = wins
        report["faster"] = bool(
            med[winner] < min(med["wet"], med["direct"])
            and (repeats == 1 or (med[winner] <= 0.95 * med["wet"] and wins >= 2))
        )
        report["pass"] = bool(
            report["faster"] and metrics[winner]["passes"] and metrics["wet"]["passes"]
        )
    return report


if __name__ == "__main__":
    part = compare("original", ("direct", *PATCHES), shallow=True)
    answers = {"shallow": part}
    if part["best"]:
        methods = ("direct", "wet", part["best"])
        answers["original"] = compare("original", methods)
        if answers["original"]["pass"]:
            for tag in ("sleeve", "full"):
                answers[tag] = compare(tag, methods, 1)
    save("shoals", answers)
