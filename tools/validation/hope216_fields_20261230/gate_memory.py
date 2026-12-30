"""On the frozen reach, use only strictly older image information."""

from dataclasses import asdict
import sys
import numpy as np
from field_sources import HERE, read, sha, emit
from scene_pairs import scenes, sealed
from field_scores import compared
from field_model import PRIMARY, REFERENCE, predict, geometry, digest_maps
from field_transfer import gates
from fieldstore import Ledger, Forcing

METHOD = "observed_pan"


def isolated(history, full, depth):
    if not np.isfinite(depth) or depth <= 0.0:
        raise ValueError("Depth must be positive")
    if not history or any(v.rain is None or v.pan is None for v in history):
        return None
    if any(b.day != a.day + 1 for a, b in zip(history, history[1:])):
        raise ValueError("Missing day")
    initial = depth / 2.0 if full else 0.0
    q = Ledger(depth / 2.0, initial, initial)
    for v in history:
        if not np.isfinite([v.rain, v.pan]).all() or min(v.rain, v.pan) < 0.0:
            raise ValueError("Unsupported weather")
        q.add_rain(v.rain)
        q.change(v.pan)
    assert abs(q.river) < 1.0e-15
    return dict(fraction=q.fraction, budget=asdict(q), residual=q.check())


def variants(day, before, input0, budget, planting, history):
    base = predict(day, input0, budget, planting)
    if budget["period"] == "later":
        assert digest_maps(base) == read(HERE / "masks.json")["dates"][day]["sha256"]
    graph = base[REFERENCE]
    selected = base[PRIMARY]
    land = geometry()[1]
    if before is None:
        wet = clear = strict = np.zeros_like(graph)
    else:
        clear, wet = before["labels"]["green_nir"]
        strict = before["agreement"]
        assert ((clear | strict) == clear).all()
    permitted = land & ~graph & budget["below"]
    certain = strict & wet & permitted
    visible = clear & wet & permitted
    residual = base["all_shelf"] - graph
    exposure = selected - graph
    assert (exposure >= 0).all() and (residual >= exposure).all()
    values = {
        REFERENCE: graph,
        PRIMARY: selected,
        METHOD: graph + certain * exposure,
        "near": graph + visible * exposure,
        "no_crop": graph + certain * residual,
        "hold": graph | certain,
        "near_hold": graph | visible,
    }
    weather = {}
    for name, start, d in [
        ("isolate", True, 0.12),
        ("deep_hold", True, 0.50),
        ("empty", False, 0.12),
    ]:
        calc = weather[name] = isolated(history, start, d)
        new = values[name] = graph.astype(float)
        if calc and before is not None:
            cover = (wet if start else ~wet) & strict & permitted
            new[cover] = calc["fraction"]
            # Unit-area ledgers apply to exactly these supported 100 m2 cells.
            calc["area_m2"] = int(100 * cover.sum())
            calc["end_m3"] = calc["budget"]["end"] * calc["area_m2"]
            assert (
                abs((np.square(new[cover]) * d * 50.0).sum() - calc["end_m3"]) < 1.0e-7
            )
    new = values["isolated_bounds"] = np.maximum(values["empty"], values["isolate"])
    assert np.all((values["empty"] == graph) | (values["isolate"] == graph))
    for k, m in values.items():
        assert (
            (m >= graph).all()
            and (m <= 1.0).all()
            and np.array_equal(m[~permitted], graph[~permitted])
        )
        if before is None and k != PRIMARY:
            assert np.array_equal(m, graph)
    assert np.all(values[METHOD] <= selected) and np.all(
        values[METHOD] <= values["near"]
    )
    return values, weather


def replay():
    evidence = read(HERE / "pairs.json")["days"]
    budgets = read(HERE / "balance.json")["days"]
    planting = read(HERE / "planting.json")
    known = read(HERE / "policy.json")["days"] | read(HERE / "transfer.json")["days"]
    comparisons = {"development": {}, "later": {}}
    support = {}
    for d, before, now, pair, history in scenes():
        assert pair == evidence[d]["pair"]
        inputs = {k: now[k] for k in ("stage", "discharge")}
        values, weather = variants(d, before, inputs, budgets[d], planting, history)
        group = pair["group"]
        counts = comparisons[group][d] = compared(now, values)
        for k, q in counts.items():
            for p in (REFERENCE, PRIMARY):
                assert q["scores"][p] == known[d][k]["scores"][p]
        active = [k for k, v in values.items() if (v != values[REFERENCE]).any()]
        support[d] = dict(
            active=active,
            weather=weather,
            last_high=pair["previous"] if pair.get("kind") == "retreat" else None,
        )
    results = {}
    for group, records in comparisons.items():
        if not records:
            continue
        scores, tests0 = gates(records, support)
        results[group] = dict(gates=tests0, totals=scores)
    return dict(
        method=METHOD,
        lock=sealed(),
        source=sha(HERE / "pairs.json"),
        days=comparisons,
        columns=["false wet", "missed wet", "sum squared fractional error"],
        results=results,
        support=support,
    )


def tests():
    def forcing(day, r, e):
        return Forcing(day, None, r, e, None)

    days = [forcing(i, 0.0, 0.01) for i in range(6)]
    assert abs(isolated(days, True, 0.12)["fraction"] - 0.5) < 1.0e-13
    assert isolated(days, False, 0.12)["fraction"] == 0.0
    assert isolated([forcing(1, None, 0.01)], True, 0.12) is None
    assert isolated([forcing(1, 1.0, 0.0)], False, 0.12)["fraction"] == 1.0
    assert isolated([forcing(1, 0.0, 1.0)], True, 0.12)["fraction"] == 0.0
    for seq in [days[::2], [forcing(0, -1.0, 0.01)]]:
        try:
            isolated(seq, True, 0.12)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid history accepted")


if __name__ == "__main__":
    tests()
    if "test" not in sys.argv:
        r = replay()
        for group, out in r["results"].items():
            for k in ["reach_green_nir", "reach_green_swir", "away_green_nir"]:
                print(
                    group,
                    k,
                    [
                        (a, z["gain"], round(z["fractional_gain"]))
                        for a, z in out["totals"][k].items()
                    ],
                )
        emit(r, "memory")
