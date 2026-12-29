"""Paired time and phase errors for channel 274 flow at the published gauge."""

from dsj_receipt import json, np, SCR, HERE, csv_rows, report, read
from coupled import history
import sys


def check(c, arms):
    source = json.loads((HERE / "discharge-archive-2026.json").read_text())["11313433"]
    db, _ = read(source["sources"])
    f = json.loads((HERE / "dutch-paths.json").read_text())["sites"]["USGS flow"][
        "fraction"
    ]
    z = np.load(SCR / (c + "-dutch-prof.npz"))
    t = z["t"]
    old = z["q"][:, z["names"].tolist().index("USGS flow")]
    y = np.array([db.get(v, [np.nan])[0] for v in t])
    series = {"original": old}
    for arm in arms:
        a = np.load(SCR / (c + "-" + arm + "-water.npz"))
        q = a["flux"][:, a["keys"].tolist().index(274)] @ np.array([1 - f, f])
        np.testing.assert_array_equal(a["time"][2::3], t)
        series[arm] = np.interp(t, a["time"] - 150, q)
    rows = []
    for name, v in series.items():
        data = report(y, v, t)

        # The full sweep is diagnostic. Keep unshifted errors and identify the
        # nearest observed sign change at successive observed time steps.
        def reversals(w):
            good = np.isfinite(w[:-1] + w[1:]) & (w[:-1] * w[1:] < 0)
            return t[1:][good]

        times = reversals(y)
        d = np.array([np.min(abs(reversals(v) - u)) for u in times]) / 60
        rows.append(
            dict(
                case=c,
                arm=name,
                crossings=len(times),
                timing_min=d.mean(),
                max_min=d.max(),
                **data,
            )
        )
        print(name, data["rmse"], data["correlation"], d.mean(), flush=True)
    csv_rows(c + "-port-flow", rows)


if __name__ == "__main__":
    check(sys.argv[1], sys.argv[2:])
