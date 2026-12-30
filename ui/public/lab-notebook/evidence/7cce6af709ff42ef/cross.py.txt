"""Matched factorial contrasts across weather and transfer physics, without calibration."""
from pathlib import Path
import json
import sys

import numpy as np

from diagnose import DAY, lead_days, metric, uncertainty
from read_thermometers import ISSUE
from score import load_pairs


def panels(a):
    split = a[:, 0] <= ISSUE + 7*DAY
    return dict(all=metric(a), early=metric(a[split]), late=metric(a[~split]),
                daily=[metric(a[lead_days(a)==k]) if (lead_days(a)==k).any() else {"n": 0} for k in range(14)])


def compare(before, after):
    if not np.array_equal(before[:, [0, 1, 3]], after[:, [0, 1, 3]]):
        raise ValueError("Unequal measurement times, observations or persistence controls")
    paired = before.copy()
    paired[:, 3] = before[:, 2]
    paired[:, 2] = after[:, 2]
    gain = metric(before)["rmse"] - metric(after)["rmse"]
    return dict(rmse_reduction=gain, sensitivity=uncertainty(paired))


def cross(directory, ids):
    modes = ["original-held", "original-observed", "lake-held", "lake-observed"]
    samples, runs, paired = {}, {}, {}
    for m in modes:
        receipt = json.loads((directory / (m + ".json")).read_bytes())
        if receipt["mode"] != m or receipt["budget"]["relative_error"] > 1e-7:
            raise ValueError("Rejected budget")
        digest, tables = load_pairs(directory / (m + ".npz"), ids, directory / "obs.csv",
                                    candidate=m != "original-held")
        block = samples[m] = {site: entry["pairs"] for site, entry in tables.items()}
        block["pooled"] = np.concatenate(list(block.values()))
        runs[m] = dict(receipt, sha256=digest, metrics={site: panels(v) for site, v in block.items()})
    if runs["original-observed"]["weather"] != runs["lake-observed"]["weather"]:
        raise ValueError("Weather not matched")
    for law in ("original", "lake"):
        if runs[law+"-held"]["prior_sha256"] != runs[law+"-observed"]["prior_sha256"]:
            raise ValueError("Pre-issue states differ")
    for before, after in (("original-held", "original-observed"), ("lake-held", "lake-observed"),
                          ("original-held", "lake-held"), ("original-observed", "lake-observed")):
        k = before + "_to_" + after
        paired[k] = {site: compare(v, samples[after][site]) for site, v in samples[before].items()}
    interaction = {site: d["rmse_reduction"] - paired["original-held_to_original-observed"][site]["rmse_reduction"]
                   for site, d in paired["lake-held_to_lake-observed"].items()}
    return dict(runs=runs, contrasts=paired, lake_minus_original_weather_rmse_reductions=interaction)


if __name__ == "__main__":
    print(json.dumps(cross(Path(sys.argv[1]), Path(sys.argv[2])), indent=2, allow_nan=False))
