"""Extrapolate section geometries to a separate development era."""

import json
import sys
from pathlib import Path

import benches
import numpy as np
import ramp
from early import queries
from fetch import digest
from score import save
from sections import FT


def evaluate(cache, root, out):
    inputs = json.loads((root / "sections.json").read_bytes())["records"]
    files = queries()
    rows = {}
    for k in files:
        item = json.loads((cache / (k + ".json")).read_bytes())
        assert not any(r.get("rel") == "next" for r in item["links"])
        rows[k] = [r["properties"] for r in item["features"]]
        assert all(
            r["monitoring_location_id"] == "USGS-11453000"
            and "1986-01-01" <= r["time"] < "1986-06-01"
            for r in rows[k]
        )
    samples = {}
    missing = []
    for r in rows["early"]:
        matches = [
            q
            for q in rows["quality"]
            if q["field_visit_id"] == r["field_visit_id"]
            and q["parameter_code"] == "00060"
        ]
        keys = ("flow", "width", "area", "velocity")
        if (
            len(matches) != 1
            or any(
                x["field_visit_id"] == r["field_visit_id"] and x["id"] != r["id"]
                for x in rows["early"]
            )
            or not all(r["channel_" + k] for k in keys)
        ):
            missing.append(r["measurement_number"])
            continue
        assert [r["channel_" + k + "_unit"] for k in keys] == [
            "ft^3/s",
            "ft",
            "ft^2",
            "ft/s",
        ]
        q, w, a, u = [
            float(r["channel_" + k]) * FT**n
            for k, n in zip(keys, [3, 1, 2, 1], strict=True)
        ]
        if min(q, w, a, u) <= 0:
            missing.append(r["measurement_number"])
            continue
        match = matches[0]
        assert match["unit_of_measure"] == "ft^3/s" and match["time"] == r["time"]
        samples[r["measurement_number"]] = {
            "time": r["time"],
            "flow": q,
            "width": w,
            "area": a,
            "velocity": u,
            "method": r["measurement_type"],
            "rating": match["measurement_rated"],
            "approval": match["approval_status"],
            "control": match["control_condition"],
            "channel_discrepancy": q - float(match["value"]) * FT**3,
            "area_velocity_discrepancy_pct": 100 * (a * u / q - 1),
        }
    stages = {}
    if samples:
        for mode in ("all", "closure"):
            data = {
                i: v for i, v in inputs.items() if mode == "all" or benches.checked(v)
            }
            train = list(data.values())
            fit = benches.fit(train)
            alt = ramp.parameters(train)
            preds = {}
            for i, r in samples.items():
                q = r["flow"]
                baseline = benches.predict(fit, q)
                cont, extra = ramp.predict(alt, train, q)
                preds[i] = {"values": {**baseline, **cont}, "extrapolation": extra}
            scores = {}
            for keep in ("all", "closure"):
                ids = [
                    i for i, v in samples.items() if keep == "all" or benches.checked(v)
                ]
                truth = np.array(
                    [
                        [samples[i][k] for k in ("width", "area", "velocity")]
                        for i in ids
                    ]
                )
                agg = {}
                if ids:
                    for model in preds[ids[0]]["values"]:
                        y = np.array([preds[i]["values"][model] for i in ids])
                        agg[model] = {
                            "absolute": np.mean(abs(y - truth), axis=0).tolist(),
                            "log": np.mean(abs(np.log(y / truth)), axis=0).tolist(),
                        }
                scores[keep] = {"measured": ids, "metrics": agg}
            stages[mode] = {
                "training": list(data),
                "predictions": preds,
                "scores": scores,
            }
    save(
        out,
        "earlier.json",
        {
            "urls": files,
            "sha256": {k: digest(cache / (k + ".json")) for k in files},
            "incomplete": missing,
            "observations": samples,
            "tests": stages,
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    evaluate(Path(sys.argv[1]), Path(__file__).resolve().parent, Path(sys.argv[2]))
