"""Preserve locked reader and restore the JSON alias removed by lint."""

from unittest.mock import patch

import line_runs
from read_gate_plot import lock, read


def run():
    # First launch stopped before any geometry comparisons at line 265 of
    # line_runs.py. The automatic import cleanup discarded the otherwise
    # unused alias in region_inputs.py. Do not edit either frozen file.
    lock("alias")
    with patch.object(line_runs.geo, "read", read, create=True):
        line_runs.main()


if __name__ == "__main__":
    run()
