"""Check independent gauge levels and head across the barrier reach."""

import json
from datetime import datetime
from pathlib import Path

import collect
import numpy as np
import rhine
from gates import read
from support import DATA, save, utc


def check():
    start = datetime.fromisoformat(read("nl_current_pia")["start"]).timestamp()
    t = start + np.arange(1152) * 600
    # Compare station reaches, not wall pressure. Maassluis lies farther
    # inland than the first modeled section behind the barrier.
    sites = {
        "hoekvanholland.maeslantkering.beneden.noord": 0,
        "maassluis": 2,
        "europoort.hartelbrug": 14,
    }
    curves = {}
    keep = (t >= datetime.fromisoformat("2023-12-21T18:00:00Z").timestamp()) & (
        t <= datetime.fromisoformat("2023-12-22T06:00:00Z").timestamp()
    )
    for site in sites:
        obs = collect.rws.parse(
            json.loads((DATA / "thirteenth" / ("pia" + site + ".json")).read_bytes()),
            0.01,
        )
        curves[site] = rhine.interpolate([(v.t, v.value) for v in obs], t[keep], 600)
        assert np.isfinite(curves[site]).all()
    a, b, c = sites

    def metrics(eta):
        h = eta[a] - eta[b]
        pivot = h.argmax()
        k = pivot + int(np.argmax(h[pivot:] <= 0))
        return {
            "levels": {j: q.tolist() for j, q in eta.items()},
            "peak": float(h[pivot]),
            "head": h.tolist(),
            "first_nonpositive": utc(t[keep][k]) if h[k] <= 0 else None,
        }

    baseline = metrics(curves)
    z = {"times": list(map(utc, t[keep])), "observed": baseline}
    for mode in [
        "current",
        "loop-mid-lower-gates",
        read("frozen", Path(__file__).parent)["nl"],
    ]:
        path = np.array(read("section-" + mode + "-pia"))[288:][keep]
        est = metrics(
            {site: path[:, k, 0] for site, k in sites.items() if k < path.shape[1]}
        )
        est["rmse"] = {
            site: float(np.mean((curves[site] - h) ** 2) ** 0.5)
            for site, h in est["levels"].items()
        }
        est["head_rmse"] = float(
            np.mean((np.array(est["head"]) - baseline["head"]) ** 2) ** 0.5
        )
        if path.shape[1] > 14:
            est["canal_seaward_rmse"] = float(
                np.mean((curves[c] - path[:, 13, 0]) ** 2) ** 0.5
            )
        z[mode] = est
        print(
            mode, est["peak"], est["head_rmse"], est["first_nonpositive"], est["rmse"]
        )
    print("observed", baseline["peak"], baseline["first_nonpositive"])
    save("head", z)


if __name__ == "__main__":
    check()
