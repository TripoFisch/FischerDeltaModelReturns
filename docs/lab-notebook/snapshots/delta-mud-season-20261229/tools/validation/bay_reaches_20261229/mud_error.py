"""Gate the two recovered western positions and both station timescales."""

import sys, json
from pathlib import Path
import pandas as pd
import numpy as np
from blind_map import sha, HERE, SCR
from region_review import CASES
from western_score import observations, FOLDER
from meter_ec import digest

ARMS = "mudpair muds mudc mudearly mudweek mudlast mudtide mudsolo mudjoint mudjoint_neutral".split()


def score(arms, report):
    verification = json.loads((FOLDER / "verification.json").read_text())
    records = []
    hourly = []
    for c in CASES:
        loc = json.loads((HERE / (c + "-blind-map.json")).read_text())
        file = SCR / "extra" / (c + "-frozen.npz")
        assert sha(file) == loc["series"]
        with np.load(file) as x:
            t = x["t"]
            pred = {k: x[k] for k in ("cloudzero", "inverse")}
        for a in arms:
            with np.load(SCR / (c + "-" + a + ".npz")) as p:
                np.testing.assert_array_equal(p["t"], t)
                pred[a] = p["western"]
            assert pred[a].shape == (len(t), 4) and np.isfinite(pred[a]).all()
        lead = (t - t[0] + 900) / 3600
        for site in ("SNC", "CYG"):
            readings, meta = observations(c, site, t, verification)
            for duration, obs in readings.items():
                hold = obs["hold"]
                for kind in ("ec", "raw"):
                    for j, (station, ch, pos) in enumerate(loc["points"]):
                        if not station.startswith(site + "-"):
                            continue
                        for a, z in [
                            *pred.items(),
                            ("hold", np.full((len(t), 4), hold)),
                        ]:
                            y = obs[kind]
                            ok = np.isfinite(y) & np.isfinite(z[:, j])
                            error = z[:, j] - y
                            for key, l, r in [
                                ("whole", 0, 336),
                                ("week1", 0, 168),
                                ("week2", 168, 336),
                                ("day14", 312, 336),
                                ("d1-2", 0, 48),
                                ("d6-10", 120, 240),
                                ("d3-5", 48, 120),
                                ("d11-14", 240, 336),
                            ]:
                                mask = ok & (lead > l) & (lead <= r)
                                if mask.sum() < 24:
                                    continue
                                e = error[mask]
                                records.append(
                                    dict(
                                        case=c,
                                        site=site,
                                        loc=station.split("-")[1],
                                        rate=duration,
                                        method=kind,
                                        band=key,
                                        arm=a,
                                        n=int(mask.sum()),
                                        bias=e.mean(),
                                        rmse=np.mean(e * e) ** 0.5,
                                        mae=abs(e).mean(),
                                        mean=y[mask].mean(),
                                        sd=y[mask].std(),
                                    )
                                )

                            if (
                                duration == "E"
                                and kind == "ec"
                                and station.endswith("-agency")
                            ):
                                for j0 in range(0, len(t), 100):
                                    h = (
                                        ok
                                        & (lead > j0 * 0.25)
                                        & (lead <= (j0 + 100) * 0.25)
                                    )
                                    if not h.any():
                                        continue
                                    e = error[h]
                                    hourly.append(
                                        dict(
                                            case=c,
                                            site=site,
                                            arm=a,
                                            first_h=j0 * 0.25,
                                            n=len(e),
                                            bias=e.mean(),
                                            background=len(e) * e.mean() ** 2,
                                            tide=((e - e.mean()) ** 2).sum(),
                                            square=e @ e,
                                            mean=y[h].mean(),
                                            forecast=z[h, j].mean(),
                                        )
                                    )
    p = pd.DataFrame(records)
    p.to_csv(HERE / (report + "-slough.csv"), index=False)
    d = pd.DataFrame(hourly)
    np.testing.assert_allclose(d.background + d.tide, d.square)
    d.to_csv(HERE / (report + "-background.csv"), index=False)
    x = p.query("loc=='agency' and rate=='E' and method=='ec'")
    primary = x[x.band == "whole"].pivot(
        index=["case", "site"], columns="arm", values="rmse"
    )
    r = (primary.div(primary.cloudzero, axis=0) - 1) * 100
    print(
        pd.DataFrame(
            dict(
                mean=primary.mean(),
                pct=r.mean(),
                wins=(r < 0).sum(),
                veto=(r > 5).sum(),
                hold=(primary.sub(primary.hold, axis=0) < 0).sum(),
                worst=r.max(),
            )
        )
        .round(2)
        .to_string()
    )
    print(
        x.query("band=='whole'")
        .groupby(["arm", "site"])
        .rmse.mean()
        .unstack()
        .round(1)
        .to_string()
    )
    flag = d[d.arm == "cloudzero"].groupby("site").sum(numeric_only=True)
    print("background shares", flag.background / flag.square)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        score(ARMS, "westmud")
    else:
        score(sys.argv[2:], sys.argv[1])
