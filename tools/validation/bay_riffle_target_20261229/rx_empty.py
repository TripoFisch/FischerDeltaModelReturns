"""Preserve a missing diagnostic when no launch admits a hatchery fraction."""

import runpy
from unittest.mock import patch

import numpy as np

import rx_model


class Summary:
    def __getattr__(self, name):
        return getattr(np, name)

    @staticmethod
    def quantile(values, levels):
        # Only fraction diagnostics use this call in rx_model. The synthetic
        # missing-flow case has no supported fractions, hence no quantiles.
        if not len(values):
            return None
        return np.quantile(values, levels)


if __name__ == "__main__":
    with patch.object(rx_model, "np", Summary()):
        runpy.run_module("rx_fit", run_name="__main__")
