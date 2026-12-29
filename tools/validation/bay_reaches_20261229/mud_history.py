"""Audit antecedents on their own clock. Do not read the scored period."""

from sherman import SCR, HERE, save
from marsh import clock, sha, CASES
from beldon_check import screened, array
from region_review import csv_rows
from meter_ec import digest
import json, numpy as np


def antecedents():
    logs = json.loads((HERE / "mud-inputs.json").read_bytes())
    metadata = {}
    summary = []
    for c in CASES:
        issue, _ = clock(c)
        times = np.arange(issue - 7 * 86400 + 300, issue + 1, 300)
        assert times.size == 2016
        x = {}
        stats = {}
        for key, step in (("E", 900), ("H", 3600)):
            path = SCR / "previous" / (c + "-pre-" + key + ".json")
            r = logs["hashes"][path.name]
            assert sha(path) == r["sha256"] and r["issue"] == issue
            values = json.loads(path.read_bytes())
            data = []
            for site in ("SNC", "CYG"):
                raw, ok, a = screened(values, issue, issue, step, 7, site)
                assert all(p.t <= issue for p in raw)
                stats[key + site] = a
                y = array(ok, times)
                assert np.isfinite(y).sum() > 0
                use = np.where(np.isfinite(y))[0]
                summary.append(
                    dict(
                        case=c,
                        site=site,
                        source=key,
                        count=len(use),
                        latest_min=(issue - times[use[-1]]) / 60,
                        mean7=np.nanmean(y),
                        mean25=np.nanmean(y[-300:]),
                        earlier25=np.nanmean(y[-372:-72]),
                        last=y[use[-1]],
                        max_gap_min=5 * np.diff(np.r_[0, use, 2015]).max(),
                        removed=a["spikes_removed"],
                    )
                )
                data.append(y)
            x[key] = np.array(data).T
            stats[key] = digest(x[key])
        use = np.isfinite(x["E"] + x["H"])
        stats["shared"] = int(use.sum())
        stats["shared_rmse"] = np.mean((x["E"][use] - x["H"][use]) ** 2) ** 0.5
        metadata[c] = stats
        np.savez_compressed(SCR / (c + "-antecedents.npz"), t=times, **x)
    csv_rows("mud-antecedents", summary)
    save("mud-antecedents.json", metadata)


if __name__ == "__main__":
    antecedents()
