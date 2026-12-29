"""Test two possible day boundaries on the original, untouched EC archive."""

from datetime import datetime, UTC
import numpy as np
from replay_tide import PRIOR, EMM
from breach import save

REPORT = [
    ("sep03", "09-04", 248, 349, 867, 289, 361, 546),
    ("sep03", "09-05", 291, 374, 623, 323, 396, 555),
    ("oct03", "10-04", 614, 973, 2382, 700, 954, 1759),
    ("oct03", "10-05", 531, 939, 2146, 610, 915, 1567),
    ("oct18", "10-19", 1102, 2127, 3537, 1244, 1915, 2908),
    ("oct18", "10-20", 774, 1686, 3023, 1068, 1644, 2524),
]


def main():
    results = {}
    for shift in (7, 8):
        rows = results[str(shift)] = {}
        for c, day, *values in REPORT:
            start = (
                datetime.fromisoformat("2026-" + day)
                .replace(hour=shift, tzinfo=UTC)
                .timestamp()
            )
            with np.load(PRIOR / (c + "-observed.npz")) as z:
                t = z["t"]
                x = z["actual"][
                    (t >= start) & (t < start + 86400), z["names"].tolist().index(EMM)
                ]
            r = rows[day] = dict(
                n=int(np.isfinite(x).sum()), top=values[:3], bottom=values[3:]
            )
            if r["n"] == 96 and min(values) > 0:
                stats = np.array([x.min(), x.mean(), x.max()])
                delta = np.abs(stats - np.array(values).reshape(2, 3))
                r.update(
                    stats=stats.tolist(),
                    absolute_difference=delta.tolist(),
                    closer_top=bool(np.all(delta[0] < delta[1])),
                )
        print(shift, [(k, v["n"], v.get("closer_top")) for k, v in rows.items()])
    save("sonde-identity.json", results)


if __name__ == "__main__":
    main()
