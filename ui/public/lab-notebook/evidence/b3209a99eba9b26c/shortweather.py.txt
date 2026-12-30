"""Evaluate channel temperatures after every candidate weather replay completes."""

import numpy as np
from campaign import LAYOUT, LOCAL, TARGETS, read, reference, report
from run_weather import MODES, digest

LABELS = ("channel", *MODES[1:])


def compute(d):
    t, expected, m = reference(d)
    log = {}
    forecast = {s: {} for s in TARGETS}
    for name, code in zip(LABELS, MODES, strict=True):
        place = LOCAL / "forcing" / code
        receipt = read(place / (d + "-receipt.json"))
        output = place / (d + "-all.npz")
        assert receipt["columns"] == digest(output)
        assert receipt["water"] == m["water"] and receipt["issue"] == m["issue"]
        assert receipt["thermal"] == digest(place / (d + "-C.npz"))
        with np.load(output) as a:
            np.testing.assert_array_equal(a["times"][: len(t)], t)
            for j, s in enumerate(TARGETS):
                pos = list(LAYOUT).index(s)
                values = a["temperatures"][: len(t), pos].astype(float)
                np.testing.assert_array_equal(
                    values[t <= m["issue"] + receipt["supported_s"]],
                    expected[t <= m["issue"] + receipt["supported_s"], j],
                )
                forecast[s][name] = values
        log[name] = receipt
    return forecast, t, {"issue": m["issue"], "modes": log}


if __name__ == "__main__":
    report("shortweather", LABELS, compute)
