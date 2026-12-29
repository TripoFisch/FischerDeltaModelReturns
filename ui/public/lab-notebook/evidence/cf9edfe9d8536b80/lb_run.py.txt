"""Keep the same memory layout in the full batch and launch masking checks."""

from unittest.mock import patch

import numpy as np

from lb_data import YEARS
from lb_score import check_small, estimates, study


def time_contiguous(d, x, p):
    # A transposed stacked history can use different reduction orders when
    # the leading size changes from all starts to one. Move the 96 historical
    # slots together, without changing their order or any model operation.
    return estimates(np.ascontiguousarray(d), x, p)


if __name__ == "__main__":
    print("Enumerations", check_small())
    with patch("lb_score.estimates", time_contiguous):
        for year in YEARS:
            study(year)
