"""Replicate the earlier data-copy step to keep exact floating-point arithmetic."""

from unittest.mock import patch

import numpy as np
from cp_model import subset
from forcing_source import shift

import az_model
from az_run import main


def same_copy(x, indices):
    # The previous pulse replay applies shift at zero even in its nominal
    # configuration. This changes memory order of history and latest values.
    mask = np.zeros(len(x["time"]), dtype=bool)
    mask[indices] = True
    packed = subset(x, indices)
    original = shift(subset(x, mask), 0)
    for k, v in packed.items():
        np.testing.assert_array_equal(v, original[k])
    return original


if __name__ == "__main__":
    with patch.object(az_model, "subset", same_copy):
        main()
