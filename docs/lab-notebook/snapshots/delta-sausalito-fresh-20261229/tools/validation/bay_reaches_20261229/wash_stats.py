"""Join the blind water ledger to observations only after transport."""

from pathlib import Path
from region_review import SCR, HERE, CASES
import numpy as np
import pandas as pd

rows = []
windows = []
exits = []
for c in CASES:
    v = pd.read_csv(SCR / f"{c}-washout.csv")
    q = pd.read_csv(SCR / f"{c}-slough-check.csv")
    q = q[q.phase == "scored"]
    for station, a in v.groupby("station"):
        site = station[:3]
        np.testing.assert_array_equal(a.h, q.h)
        a = a.copy()
        a["error"] = q[site].to_numpy()
        a["meter"] = q[site + "true"].to_numpy()
        a["forecast"] = q[site + "model"].to_numpy()
        # The passive operator and guarded forecast use different starts.
        # A fresh inflow gives an envelope under the passive map only.
        a["required"] = np.maximum(0.0, a.meter - a.tag_salt)
        a["at_source"] = a.required / a.arrived.where(a.arrived >= 0.1)
        for day, g in a.groupby("day"):
            r = g.dropna(subset=["meter"])
            if len(r) < 24:
                continue
            d = r.mean(numeric_only=True).to_dict()
            rows.append(dict(case=c, station=station, n=len(r), **d))
        k = a[a.local <= 0.5].h
        h = a[a.original <= 0.5].h
        exits.append(
            dict(
                case=c,
                station=station,
                first_local_half=k.min(),
                first_network_half=h.min(),
                peak_later=a[a.h > 24].local.max(),
                latest=a.iloc[-1].original,
            )
        )
        if station.endswith("agency"):
            for period, z in pd.read_csv(SCR / f"{c}-slough-check.csv").groupby(
                "phase"
            ):
                for channel in [474, 476, 470, 522]:
                    for side in range(2):
                        field = z[f"q{channel}x{side}"]
                        p = field.rolling(100, min_periods=100).mean()
                        x = z[site + "bg"]
                        # At least 100 slots, 80 available EC readings.
                        use = x.notna() & p.notna()
                        windows.append(
                            dict(
                                case=c,
                                site=site,
                                channel=channel,
                                side=side,
                                phase=period,
                                n=int(use.sum()),
                                error=x[use].mean(),
                                flow=p[use].mean(),
                                corr=p[use].corr(x[use]),
                                swing=x[use].std(),
                            )
                        )
d = pd.DataFrame(rows)
d.to_csv(HERE / "wash-ages.csv", index=False)
b = pd.DataFrame(exits)
b.to_csv(HERE / "wash-half.csv", index=False)
pd.DataFrame(windows).to_csv(HERE / "wash-rolling.csv", index=False)
print(
    d[d.day.isin([1, 3, 7, 14]) & d.station.str.endswith("agency")]
    .groupby(["station", "day"])[
        [
            "original",
            "local",
            "arrived",
            "recent",
            "tag_salt",
            "local_salt",
            "salt_470",
            "salt_522",
            "meter",
            "forecast",
            "error",
            "required",
        ]
    ]
    .mean()
    .round(3)
    .to_string()
)
print(b.groupby("station").median(numeric_only=True).round(3).to_string())
print(b.groupby("station").first_network_half.count())
