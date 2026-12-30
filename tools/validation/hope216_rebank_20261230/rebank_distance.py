"""Transfer a volume-preserving image-order comparator to the 1986 open event."""

from rebank_inputs import HERE, emit, rebuild, read, sha
from retreat_area import recede, controls


def method(full, use, observed, water, step):
    assert full.shape == use.shape and not observed[~use].any()
    return recede(full, observed, water, step["remaining_m3"], 30.0)


def check(result, name):
    defects = []
    for mode, days in result["scores"].items():
        for day, sensors in days.items():
            for probe, tests in sensors.items():
                ref = tests["mapped"]
                item = tests[name]
                a, b = ref["total"], item["total"]
                if day.endswith("05-08"):
                    passed = b["wrong"] <= a["wrong"] and b["square"] <= a["square"]
                else:
                    passed = b["wrong"] < a["wrong"] and b["square"] < a["square"]
                if not passed:
                    defects.append([mode, day, probe, "total"])
                for stat in ("false", "missed"):
                    if b[stat] > a[stat]:
                        defects.append([mode, day, probe, stat])
                if item["fringe"]["wrong"] > ref["fringe"]["wrong"]:
                    defects.append([mode, day, probe, "margin"])
    for r in result["methods"]:
        if name in r["checks"] and r["checks"][name]["unsupported"]:
            defects.append(
                [r["rate"], r["target"], r["operator"], r["training"], "dry support"]
            )
    return dict(passed=not defects, issues=defects)


def run():
    tests = controls()
    r = rebuild(method)
    base = read(HERE / "baseline.json")
    assert all(
        r[k] == base[k]
        for k in ("steps", "observed", "receipts", "available", "normally_dry")
    )
    assert len(r["methods"]) == 24
    assert all(
        v["checks"]["uniform"]["equivalent_error_m3"] is not None
        or v["projected_m2"] == 0.0
        for v in r["methods"]
    )
    for mode, days in r["scores"].items():
        for day, items in days.items():
            for op, values in items.items():
                assert values["mapped"] == base["scores"][mode][day][op]["mapped"]
    r["earlier"] = sha(HERE / "baseline.json")
    r["tests"] = tests
    r["gates"] = {name: check(r, name) for name in ["uniform", "center", "margin"]}
    return r


def display(r):
    for mode, days in r["scores"].items():
        for day, v in days.items():
            first = v["vote"]
            print(
                mode,
                day,
                [
                    (m, y["total"]["wrong"], round(y["total"]["square"]))
                    for m, y in first.items()
                ],
            )
    print({m: v["passed"] for m, v in r["gates"].items()})


if __name__ == "__main__":
    data = run()
    display(data)
    emit(data, "distance")
