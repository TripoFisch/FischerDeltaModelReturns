"""Score direct daily mean swaps on the original matched support."""

from unittest.mock import patch

import shortweather
from run_patterns import MODES

CHOICES = ("all", "week", "observed", *MODES)
LABELS = ("channel", *CHOICES[1:])


def compute(d):
    with (
        patch.object(shortweather, "MODES", CHOICES),
        patch.object(shortweather, "LABELS", LABELS),
    ):
        return shortweather.compute(d)


if __name__ == "__main__":
    shortweather.report("synoptic", LABELS, compute)
