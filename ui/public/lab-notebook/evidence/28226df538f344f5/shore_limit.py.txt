"""Constrain each attempted movement to a single connected partial-cover unit."""

import numpy as np
from scipy.ndimage import label, find_objects, distance_transform_edt
from rebank_inputs import HERE, read, emit, rebuild, sha
from retreat_area import fill
from rebank_distance import check, display


def bounded(full, use, observed, water, step):
    wet = observed & water
    dry = observed & ~water
    allowed = use & wet & (full > 0) & (full < 1)
    ids, n = label(allowed)
    distances = (
        distance_transform_edt(~dry) if dry.any() else np.zeros_like(full, float)
    )
    results = {
        k: full.copy() for k in ["uniform", "inward", "outward", "more_wet", "less_wet"]
    }
    moved = 0
    maximum = 0.0
    isolated = 0
    for i, box in enumerate(find_objects(ids), 1):
        part = ids[box] == i
        data = full[box][part]
        if len(data) == 1:
            isolated += 1
            continue
        target = float(data.sum())
        dist = distances[box][part]
        if np.ptp(data) > 0 or np.ptp(dist) > 0:
            moved += 1
        for key, rank in [
            ("inward", -dist),
            ("outward", dist),
            ("more_wet", -data),
            ("less_wet", data),
            ("uniform", np.zeros_like(data)),
        ]:
            value = fill(rank, target)
            maximum = max(maximum, abs(float(value.sum()) - target) * 900.0)
            results[key][box][part] = value
    surface = float(full.sum()) * 900.0
    checks = {}
    for key, value in results.items():
        assert np.array_equal(full[~allowed], value[~allowed])
        total = float(value.sum()) * 900.0
        assert maximum < 1.0e-6 and abs(total - surface) < 1.0e-6
        volume = step["remaining_m3"]
        residual = abs(total * (volume / surface) - volume) if surface else None
        assert residual is None or residual < 1.0e-5
        checks[key] = dict(
            changed=int((np.abs(value - full) > 1.0e-12).sum()),
            area_error_m2=abs(total - surface),
            equivalent_error_m3=residual,
            shift_m2=450.0 * float(np.abs(value - full).sum()),
            unsupported=int(((full == 0.0) & (value > 0.0)).sum()),
        )
        assert checks[key]["unsupported"] == 0
    return results, dict(
        parts=n,
        isolated=isolated,
        mixed=int(allowed.sum()),
        can_change=moved,
        max_patch_error_m2=maximum,
        checks=checks,
    )


def tests():
    f = np.array([[1.0, 0.3, 0.5, 0.2, 0.0, 0.6], [1.0, 1.0, 0.2, 0.4, 0.0, 1.0]])
    good = np.ones_like(f, bool)
    wet = f > 0.0
    observed = good.copy()
    observed[1, 3] = False
    step = {"remaining_m3": 100.0}
    v, proof = bounded(f, good, observed, wet, step)
    assert proof["parts"] == 2 and proof["isolated"] == 1
    assert v["more_wet"][0, 2] == 1.0
    for a in v.values():
        assert a[0, 5] == 0.6 and a[1, 3] == 0.4 and a[0, 0] == 1.0 and a[0, 4] == 0.0
    q = lambda x: x[:, ::-1].T
    other, _ = bounded(q(f), q(good), q(observed), q(wet), step)
    for k in v:
        assert np.allclose(q(v[k]), other[k])
    unchanged, _ = bounded(f, good, ~good, wet, step)
    assert all(np.array_equal(z, f) for z in unchanged.values())
    return dict(isolated=True, bounds=True, transform=True, support=True, priority=True)


def omissions(scores):
    # The least accurate date / delivery combinations use the largest prior
    # nine-sample binary error, independent of any alternative.
    keys = [(mode, d) for mode, events in scores.items() for d in events]
    count = lambda k: scores[k[0]][k[1]]["vote"]["mapped"]["total"]["wrong"]
    worst = sorted(keys, key=count, reverse=True)[:2]
    output = {}
    for view in ("vote", "symmetric"):
        for cut in (False, True):
            selected = [
                scores[m][d][view] for m, d in keys if not cut or (m, d) not in worst
            ]
            output[view + ("_omit" if cut else "_all")] = {
                k: {
                    z: {stat: sum(t[k][z][stat] for t in selected) for stat in t0}
                    for z, t0 in item.items()
                }
                for k, item in selected[0].items()
            }
    return dict(worst=[list(k) for k in worst], totals=output)


def run():
    test = tests()
    r = rebuild(bounded)
    base = read(HERE / "baseline.json")
    assert all(
        r[k] == base[k]
        for k in ("receipts", "steps", "available", "normally_dry", "observed")
    )
    r.update(
        synthetic=test,
        baseline=sha(HERE / "baseline.json"),
        omissions=omissions(r["scores"]),
        gates={
            k: check(r, k)
            for k in ("uniform", "inward", "outward", "more_wet", "less_wet")
        },
    )
    return r


if __name__ == "__main__":
    result = run()
    display(result)
    emit(result, "shore")
