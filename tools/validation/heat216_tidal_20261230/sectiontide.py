"""Exchange channel-mean and longitudinal sensor calculations independently."""

import numpy as np
from scenes import compose
from sections import fraction, review
from targets import predict

MODES = ("section", "local", "water_only", "loss_only")


def effect(frame, name, params, db):
    sensor = compose(db, name, params, "section")
    expected = predict(db, name, params, "section")[0]["rolling"]
    np.testing.assert_allclose(sensor.base, expected, atol=1e-10, rtol=0)
    delta = sensor.thermal - frame.thermal
    return {
        "section": sensor.thermal,
        "local": sensor.base,
        "water_only": frame.base + (1 - frame.damping) * delta,
        "loss_only": sensor.base - (1 - sensor.damping) * delta,
    }, {
        "location": float(fraction(name, frame.length)),
        "mean_abs_gap": float(np.abs(delta).mean()),
        "max_gap": float(np.abs(delta).max()),
    }


if __name__ == "__main__":
    review("sectiontide", MODES, effect)
