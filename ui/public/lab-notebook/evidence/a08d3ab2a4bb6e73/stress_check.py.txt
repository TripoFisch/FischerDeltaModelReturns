"""Challenge local improvements without deleting any observations."""

import os
import json
from pathlib import Path
from unittest.mock import patch
import sys

import numpy as np
import paired_review as p
from compare_west import broad
from instrument_stress import CONDITIONS, PREFIX, RISK
from breach import HERE, save


def assess(which, *, transform=None, label=""):
    hyp = Path(os.environ["RESEARCH"]) / "hypothesis"
    study = json.loads((HERE / (PREFIX + "stress-scope.json")).read_text())
    index = {}
    for c in p.CASES:
        result = index[c] = {}
        for tag in [m + str(k) for k in study["channels"] for m in which]:
            result[tag] = json.loads(
                (hyp / c / "sensitivity" / (PREFIX + tag + ".json")).read_text()
            )
            assert study["name"] == result[tag]["candidate"]
    tags = list(index["aug19"])
    title = label + PREFIX + "robust-" + "-".join(which)
    save(title + "-index.json", index)
    original = p.get

    def get(c, a):
        if a == "prior":
            return original(c, a)
        key, side = a.split("_")
        evidence = index[c][key][side]
        if "reused" in evidence:
            archive = original(c, evidence["reused"])
        else:
            archive = np.load(hyp / c / "sensitivity" / (evidence["sha"] + ".npz"))
        if side == "trial" and transform is not None:
            from contextlib import nullcontext

            with archive as z:
                return nullcontext(
                    dict(t=z["t"], y=transform(c, index[c][key], z["t"], z["y"]))
                )
        return archive

    arms = [k + "_" + s for k in tags for s in ("prior", "trial")]
    summary = {}
    with patch.object(p, "get", get), patch.object(p.ts, "get", get):
        results = p.truth(arms)
        data = {c: p.ts.evaluate(c, arms)[0] for c in p.CASES}
    arrays = {}
    for tag in tags:
        ref, arm = tag + "_prior", tag + "_trial"
        records = {}
        for c in p.CASES:
            records[c] = {
                b: {s: {**z, "prior": z[ref]} for s, z in band.items()}
                for b, band in data[c].items()
            }
        effect = broad(records, arm)
        station = effect["bands"]
        vals = {}
        for key, v in station.items():
            guard = not v["losses"] and v["new"] >= v["control"]
            if key.startswith(("whole-", "week2-")):
                guard &= max(v["mean"], v["median"]) <= 1e-10
            vals[key] = dict(
                worst=v["worst"],
                mean=v["mean"],
                median=v["median"],
                new=v["new"],
                previous=v["control"],
                losses=len(v["losses"]),
                ok=bool(guard),
            )
        extra = {}
        for h in ("whole", "five"):
            stats = results["stats"][h]
            before, after = stats[ref], stats[arm]
            extra[h] = dict(
                wins=[before["wins"], after["wins"]],
                rmse=[before["mean_rmse"][ref], after["mean_rmse"][arm]],
            )
        ok = (
            all(v["ok"] for v in vals.values())
            and station["whole-all"]["mean"] < 0
            and all(
                v["wins"][0] <= v["wins"][1] and v["rmse"][1] <= v["rmse"][0]
                for v in extra.values()
            )
        )
        summary[tag] = dict(bands=vals, verified=bool(ok), matched=extra)
        for c in p.CASES:
            bysite = records[c]
            arrays[c + tag] = np.array(
                [
                    [
                        [
                            row[a]["rmse"] if row[a] else np.nan
                            for a in (ref, arm, "hold")
                        ]
                        for row in b.values()
                    ]
                    for b in bysite.values()
                ]
            )
    np.savez_compressed(
        HERE / (title + "-sites.npz"),
        bands=list(bysite),
        sites=list(bysite["whole"]),
        **arrays,
    )
    save(title + "-summary.json", summary)
    for m in which:
        z = {k: v for k, v in summary.items() if k.startswith(m)}
        fails = [k for k, v in z.items() if not v["verified"]]
        peak = max(
            (v["worst"][2], k, b, v["worst"][:2])
            for k, x in z.items()
            for b, v in x["bands"].items()
        )
        print(
            m,
            len(z),
            len(fails),
            fails[:12],
            peak,
            min(
                v["bands"]["whole-all"]["new"] - v["bands"]["whole-all"]["previous"]
                for v in z.values()
            ),
        )


if __name__ == "__main__":
    if RISK:
        sys.argv.remove("--risk")
    assess(sys.argv[1:] or CONDITIONS)
