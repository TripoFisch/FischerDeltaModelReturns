"""Score six fixed, paired surface and bottom daily summaries at both day boundaries."""

from breach import HERE, save
from common_screen import screen
from sonde import REPORT
import numpy as np


def comparisons(arms, group="vertical"):
    checks = screen(group, arms, 495)
    out = {}
    for a in arms:
        rows = out[a] = {}
        valid = checks[a]["safe"]
        for h in (7, 8):
            d = rows[str(h)] = {}
            for c, day, *r in REPORT:
                t = np.datetime64(f"2026-{day}T00:00:00", "s").astype(int) + 3600 * h
                with np.load(HERE / (c + "-" + a + ".npz")) as p:
                    pair = p["logs"][(p["t"] >= t) & (p["t"] < t + 86400)]
                    assert len(pair) == 96
                    up, down = pair[:, 2], pair[:, 5]
                    d[day] = dict(
                        obs=[r[1] - r[4], r[2] - r[0] - r[5] + r[3]],
                        forecast=[up.mean() - down.mean(), np.ptp(up) - np.ptp(down)],
                    )
            o = np.array([z["obs"] for z in d.values()])
            v = np.array([z["forecast"] for z in d.values()])
            ratio = v / o
            covered = ((ratio >= 0.5) & (ratio <= 2)).sum(0)
            print(
                a,
                h,
                covered.tolist(),
                np.round(np.median(abs(ratio), axis=0), 4).tolist(),
            )
            valid = valid and min(covered) > len(ratio) / 2
        rows["qualified"] = bool(valid)
    save(group + "-fit.json", out)


if __name__ == "__main__":
    comparisons(["column" + a for a in ["memory", "depth", "instant", "delay"]])
