"""Does the PCT station series follow measured km 66 or calculated km 64?"""

import json
import numpy as np
from replay_tide import PRIOR, CASES
from breach import save, HERE

# DWR daily summaries in west_field.md, dates within replay only, mS/cm.
# Do not fill missing calculated km 64 values. Also check the 3 days
# selected from station evidence before inspecting the measurement series.
REPORT = {
    4: (18.74, 19.57),
    5: (18.38, 19.28),
    6: (18.38, 19.28),
    7: (18.65, 19.50),
    8: (18.80, 19.62),
    20: (19.73, 20.36),
    21: (19.83, 20.43),
    23: (19.81, 20.42),
    24: (19.32, 20.03),
    25: (19.98, 20.55),
    28: (19.98, 20.56),
}


def run():
    detail = {}
    for offset in (7, 8):
        rows = []
        for d, (km66, km64) in REPORT.items():
            c = "oct03" if d < 18 else "oct18"
            t = (
                np.datetime64(f"2026-10-{d:02d}T00:00:00", "s").astype(int)
                + 3600 * offset
            )
            with np.load(PRIOR / (c + "-observed.npz")) as z:
                i = z["names"].tolist().index("Sacramento R at Port Chicago")
                y = z["actual"][(z["t"] >= t) & (z["t"] < t + 86400), i] / 1000
                n = int(np.isfinite(y).sum())
                row = dict(day=d, n=n, km66=km66, km64=km64, selected=d in (4, 5, 20))
                if n > 0:
                    m = np.nanmean(y)
                    row.update(observed=m, err66=abs(m - km66), err64=abs(m - km64))
                rows.append(row)
        detail[str(offset)] = rows
        err = np.array([[r["err66"], r["err64"]] for r in rows if r["n"] >= 87])
        print(
            offset,
            [r["n"] for r in rows],
            sum(r["err66"] < r["err64"] for r in rows),
            len(err),
            (err[:, 0] < err[:, 1]).sum(),
            np.round(np.median(err, 0), 4),
        )
    save("port-daily.json", detail)
    values = []
    for c in CASES:
        r = json.loads((HERE / (c + "-survey.json")).read_text())["positions"]["PCT"]
        values.append(
            [
                r["reference"]["rmse"],
                r["cases"]["DWR 2026 PCT66"]["score"]["rmse"],
                r["hold"]["rmse"],
            ]
        )
    print("mean over six original actual-position hold", np.mean(values, 0))


if __name__ == "__main__":
    run()
