"""Timing offsets and the role of a shared radiometric offset."""

from collections import Counter
import numpy as np
from inputs import HERE, read, digest, emit
from support import group


def run():
    dates = read(HERE / "dates.json")
    supported = [v for v in dates["observations"].values() if "standard" in v]
    selected = [dates["observations"][d] for d in dates["selected"]]
    counts = Counter(v.get("reason", "used") for v in dates["observations"].values())

    def summarize(records):
        delta = [v["delta_s"] for v in records]
        result = dict(
            n=len(records), earliest_s=min(delta), latest_s=max(delta), clock={}
        )
        for case in ("seasonal", "catalog"):
            valid = [
                r
                for r in records
                if r[case]["supported"] and r["standard"]["supported"]
            ]
            if not valid:
                continue
            changes = sum(
                group(r[case]["discharge"]) != group(r["standard"]["discharge"])
                for r in valid
            )
            stage = np.array([r[case]["stage"] - r["standard"]["stage"] for r in valid])
            flow = np.array(
                [r[case]["discharge"] - r["standard"]["discharge"] for r in valid]
            )
            result["clock"][case] = dict(
                usable=len(valid),
                class_changes=changes,
                height_abs_m=np.percentile(abs(stage), [50, 90, 100]).tolist(),
                flow_abs_m3s=np.percentile(abs(flow), [50, 90, 100]).tolist(),
            )
        return result

    controls = {}
    sample = np.arange(0.0, 12000.0, 100.0)
    for name, x in dates["examples"].items():
        if x["offset"] is None:
            continue
        y = (sample + x["offset"]) / x["scale"]
        assert np.array_equal(
            y[:, None] > y[None, :], sample[:, None] > sample[None, :]
        )
        controls[name] = len(y) ** 2
    return dict(
        input=digest(HERE / "dates.json"),
        percentiles=[50, 90, 100],
        omissions=counts,
        support=summarize(supported),
        selection=summarize(selected),
        contrast_controls=controls,
    )


if __name__ == "__main__":
    result = run()
    print(result)
    emit(result, "timing")
