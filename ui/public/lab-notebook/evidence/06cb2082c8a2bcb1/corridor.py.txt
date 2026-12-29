"""Follow the measured lower quartile widths without fitting a hydraulic result."""

from pathlib import Path
import json, sys
from axial import launch_wide, WIDEN

if __name__ == "__main__":
    model = json.loads((Path(__file__).parent / "corridor.json").read_text())
    for label, source, key in [
        ("narrowcut", "positive", "min"),
        ("typicalcut", "positive", "median"),
        ("strictcut", "strong", "median"),
        ("classcut", "water", "median"),
    ]:
        WIDEN[label] = model[source][key + "_share"]
    launch_wide(*sys.argv[1:])
