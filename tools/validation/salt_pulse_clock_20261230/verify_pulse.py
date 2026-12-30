"""Score only after all model archives have been frozen."""

import sys
from pathlib import Path

import pulse_clock
from assess_memory import evaluate

if __name__ == "__main__":
    evaluate(Path(sys.argv[1]), pulse_clock, Path(__file__).resolve().parent)
