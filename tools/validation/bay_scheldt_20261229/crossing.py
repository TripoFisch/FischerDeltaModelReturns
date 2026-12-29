"""Independent, once-only three-gauge hydraulic check after source freeze."""

from pathlib import Path
from unittest.mock import patch

import numpy as np

import seal
from reserve import TESTS

STEPS = (300, 150)
BASES = ("current", "span")
MAIN = ("candidate", "bisected")
AUX = ("serial_effective", "braid_current", "braid_effective")
MASKS = ("paired", "both_00")
CASES = BASES + MAIN + AUX + ("exterior",)


def models(mod):
    old = mod["zeenetwork"].run
    inlet = mod["barrier"].PRIMARY
    effective = mod["effective"].EFFECTIVE
    three = mod["branches"].run
    split = mod["footprints"].run

    def native(name):
        return lambda *inputs: three(*inputs, name, ("braid", 0, 1, 1500))

    return {
        "current": lambda *inputs: old(*inputs, None),
        "span": lambda *inputs: old(*inputs, inlet),
        "candidate": native("geometry"),
        "bisected": lambda *inputs: split(*inputs, "geometry", ("bisect", 0, 1, 750)),
        "serial_effective": lambda *inputs: old(*inputs, effective),
        "braid_current": native("current"),
        "braid_effective": native("effective"),
    }


def daily(series, result, meta, endpoints, carrier=False):
    _, score, end = endpoints
    counter = []
    for site in meta.TARGETS:
        t, x, good = series[site]
        s, y, boundary_good = series[meta.BOUT]
        shared = np.intersect1d(np.intersect1d(s, t), np.arange(score, end + 1, 600))
        i = np.searchsorted(t, shared)
        j = np.searchsorted(s, shared)
        k = np.searchsorted(result["times"], shared)
        assert np.array_equal(result["times"][k], shared)
        residual = (y[j] if carrier else result["stages"][site][k]) - x[i]
        days = np.minimum(13, (shared - score) // 86400)
        masks = [np.ones(len(shared), bool), good[i] & boundary_good[j]]
        terms = np.zeros((2, 14, 4))
        for a, m in enumerate(masks):
            v = residual[m]
            for b, f in enumerate((np.ones_like(v), v, np.abs(v), v**2)):
                terms[a, :, b] = np.bincount(days[m], weights=f, minlength=14)
        counter.append(terms)
    return np.stack(counter)


def physical(candidate, ref):
    state = candidate["hydraulics"]
    check = ref["hydraulics"]
    return {
        "coverage": min(
            candidate["minimum_coverage"], candidate["minimum_strict_coverage"]
        )
        >= 0.9,
        "starts": state["starts"] == check["starts"]
        and state["first_closed"] == check["first_closed"],
        "leak": state["max_abs_flow_shut_m3s"] < 0.01,
        "pressure": min(
            state["worst_signed_power_w"], state["pool_worst_signed_power_w"]
        )
        >= -1.0,
        "volume": state["net_storage_fraction_prism"] < 0.001,
        "positive": state["min_channel_average_section_m2"] > 0.0
        and state["min_pool_volume_m3"] >= 0.0,
    }


def rms(matrix):
    count, _bias, _mae, sq = matrix.sum(axis=-2).transpose(2, 0, 1)
    assert np.all(count > 0)
    return np.sqrt(sq / count)


def compare(matrices, candidate):
    record = {}
    c = rms(matrices[candidate])
    for base in BASES + ("exterior",):
        b = rms(matrices[base])
        reduction = 1.0 - c.mean(axis=0) / b.mean(axis=0)
        worst = np.max(c / b, axis=0) - 1.0
        limits = (
            reduction > 0.0
            if base == "exterior"
            else (reduction >= 0.01) & (worst <= 0.05)
        )
        record[base] = {
            mask: {
                "mean_gain": reduction[i],
                "max_loss": worst[i],
                "accepted": limits[i],
            }
            for i, mask in enumerate(MASKS)
        }
    return record


def block_tests(matrices, label):
    checks = {}
    for days in (1, 3):
        for offset in range(15 - days):
            sub = {
                key: np.delete(data, np.s_[offset : offset + days], axis=2)
                for key, data in matrices.items()
            }
            test = compare(sub, label)
            checks[f"{offset + 1}_{days}"] = {k: test[k] for k in BASES}
    return checks


def accepted(items):
    return all(mask["accepted"] for base in items.values() for mask in base.values())


def stability(a, b):
    diff = np.abs(rms(a) - rms(b))
    pooled = np.abs(rms(a).mean(axis=0) - rms(b).mean(axis=0))
    return {
        "max_site_difference_m": diff.max(),
        "max_mean_difference_m": pooled.max(),
        "accepted": bool(diff.max() < 0.05 and pooled.max() < 0.02),
    }


def interactions(m):
    selected = (
        ("current", "braid_current"),
        ("span", "candidate"),
        ("serial_effective", "braid_effective"),
    )
    if not all(k in m for pair in selected for k in pair):
        return {"unavailable": True}
    result = {}
    previous = None
    for old, new in selected:
        shift = (rms(m[old]) - rms(m[new])).mean(axis=0)
        if previous is None:
            previous = shift
        result[old] = {
            "network_gain_m": shift.tolist(),
            "opening_gain_old_m": (rms(m["current"]) - rms(m[old]))
            .mean(axis=0)
            .tolist(),
            "opening_gain_new_m": (rms(m["braid_current"]) - rms(m[new]))
            .mean(axis=0)
            .tolist(),
            "interaction_relative_to_current_m": (shift - previous).tolist(),
        }
    return result


def replay(key, series, mods):
    data = mods["zeedata"]
    scoring = mods["validation"].pair
    retain = mods["trials"].retain
    save = mods["harness"].save
    source = {data.BOUT: series[data.BOUT]}
    trials = models(mods)
    summary = {}
    successful = True
    robust = True
    stats = {}
    for step in STEPS:
        k = str(step)
        result = {}
        matrix = {}
        for label, model in trials.items():
            try:
                sim = model(key, source, step)
                row = scoring(key, series, sim)
                retain(f"{key}-{k}-{label}", sim)
                matrix[label] = daily(series, sim, data, data.calendar(key))
                if label == "current":
                    result["exterior"] = scoring(key, series, sim, carrier=True)
                    matrix["exterior"] = daily(
                        series, sim, data, data.calendar(key), True
                    )
                result[label] = row
            except (
                RuntimeError,
                AssertionError,
                ValueError,
                IndexError,
                KeyError,
            ) as exc:
                result[label] = {
                    "failure": type(exc).__name__,
                    "detail": str(exc)[:360],
                }
        save("models-" + key + "-" + k, result)
        for label, bucket in matrix.items():
            stats[k + "_" + label] = bucket
        row = {"network_comparison": interactions(matrix)}
        row["mean_rms_m"] = {
            label: rms(arr).mean(axis=0).tolist() for label, arr in matrix.items()
        }
        if not {*BASES, *MAIN, "exterior"} <= set(matrix):
            row["missing_primary"] = True
            successful = robust = False
            summary[k] = row
            continue
        for label in MAIN:
            hypotheses = compare(matrix, label)
            health = physical(result[label], result["current"])
            omissions = block_tests(matrix, label)
            trial_ok = accepted(hypotheses) and all(health.values())
            omit_ok = all(accepted(x) for x in omissions.values())
            successful &= trial_ok
            robust &= omit_ok
            row[label] = {
                "accepted": trial_ok,
                "scores": hypotheses,
                "hydraulics": health,
                "blocked_robust": omit_ok,
                "blocked_checks": omissions,
            }
        row["spacing"] = stability(matrix["candidate"], matrix["bisected"])
        successful &= row["spacing"]["accepted"]
        summary[k] = row
    summary["timestep"] = {}
    for label in MAIN:
        if all(f"{s}_{label}" in stats for s in STEPS):
            contrast = stability(*[stats[f"{s}_{label}"] for s in STEPS])
            summary["timestep"][label] = contrast
            successful &= contrast["accepted"]
        else:
            successful = False
    filename = f"moments-{key}.npz"
    np.savez_compressed(filename, **stats)
    return {
        "valid": successful,
        "robust_when_blocked": robust,
        "steps": summary,
        "moments": filename,
        "sha256": seal.receipt(filename),
    }


def main():
    prior = seal.check()
    assert not Path("decision.json").exists()
    mods = seal.imports()
    data = mods["zeedata"]
    save = mods["harness"].save
    outcomes = {
        "lock": prior,
        "candidate": "braid0full_geometry",
        "prespecified_masks": MASKS,
        "station_order": data.TARGETS,
        "matrix": ["site", "panel", "day", "term"],
        "terms": ["n", "signed error m", "absolute error m", "squared error m²"],
        "periods": {},
    }
    for key, (begin, end) in TESTS.items():
        start = data.stamp(begin)
        target = data.utc(start + 48 * 3600).split("+")[0]
        case = {
            "calendar": [begin, target, end],
            "valid": False,
            "robust_when_blocked": False,
        }
        try:
            series, support = mods["validation"].load(key)
            case["coverage"] = support
            with patch.dict(data.CALENDAR, {key: (begin, target, end)}):
                case.update(replay(key, series, mods))
        except (
            ValueError,
            AssertionError,
            RuntimeError,
            IndexError,
            KeyError,
            OSError,
        ) as exc:
            case.update(failure=type(exc).__name__, message=str(exc)[:500])
        outcomes["periods"][key] = case
        print(
            key,
            case.get("failure"),
            case.get("message"),
            case["valid"],
            case["robust_when_blocked"],
            flush=True,
        )
    outcomes["transferred"] = all(
        item["valid"] for item in outcomes["periods"].values()
    )
    outcomes["robust"] = all(
        item["robust_when_blocked"] for item in outcomes["periods"].values()
    )
    save("decision", outcomes)


if __name__ == "__main__":
    main()
