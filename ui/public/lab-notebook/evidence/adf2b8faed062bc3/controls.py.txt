"""Delivery controls and matched summaries."""

from __future__ import annotations

import sys

from arrival_cases import display, evaluate
from source_case import output

if __name__ == "__main__":
    result = evaluate(sys.argv[1])
    output(result, sys.argv[2])
    display(result)
