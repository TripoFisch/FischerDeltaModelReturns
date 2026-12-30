"""Use the original guarded transport experiment with the new inlet predictor."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import routed
from anchor import update


def predict(t, met, past, constant):
    old, info = original(t, met, past, constant)
    y, _ = update(t, past, constant, info)
    return np.column_stack((old[:, 0], y["robust"])), info


original = routed.predict

if __name__ == "__main__":
    with patch.object(routed, "predict", predict), patch.object(routed, "MODES", ("base", "robust")):
        if sys.argv[1] == "verify":
            data = routed.verify(*map(Path, sys.argv[2:]))
            first = all(
                data["lead"][k]["equal"]["robust"] < data["lead"][k]["equal"]["base"]
                for k in ("day_1", "days_2_7")
            )
            data["first_week_bands_improved"] = first
            data["follow_up"] = first and data["checks"]["robust"]["passed"]
            print(json.dumps(data, allow_nan=False, indent=2))
        else:
            routed.run(sys.argv[1], *map(Path, sys.argv[2:]))
