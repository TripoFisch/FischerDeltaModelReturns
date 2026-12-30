"""Post-issue diagnostic only. No information passes from this script to a forecast."""

import numpy as np
from history_lock import run
from liberty import pairs


class Study:
    name = "changeair"

    def compute(self, z, controls, idx, y, lead):
        a, b = pairs(lead)
        hours = (lead[b] - 1) // 3600
        days = hours // 24
        fields = np.array([s.forecast for s in z.all] + [z.paired])
        err = fields[:, idx[b]] - fields[:, idx[a]] - (y[b] - y[a])
        rows = {}
        for day in sorted(set(days)):
            pick = days == day
            rows[str(int(day) + 1)] = [
                int(pick.sum()),
                len(set(hours[pick])),
                *err[:, pick].mean(axis=1).tolist(),
            ]
        return {"rmse": np.sqrt(np.mean(err**2, axis=1)).tolist(), "days": rows}


if __name__ == "__main__":
    run([Study()])
