"""Convert a turbidity gauge to suspended sediment for both forcing and scoring."""

import math


def ssc_from_turbidity(t: float, a: float, b: float) -> float:
    """SSC (mg/L) from turbidity by log10(SSC) = a log10(T) + b. Turbidity at
    or below zero (a sensor's floor) gives 0."""
    return 10 ** (a * math.log10(t) + b) if t > 0 else 0.0
