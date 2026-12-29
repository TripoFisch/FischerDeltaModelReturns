"""Cross the optical width estimates with an independent stage threshold."""

from overbank import perform, CHOICES
from sherman import HERE
import sys, json

if __name__ == "__main__":
    raw = json.loads((HERE / "corridor.json").read_text())["positive"]
    for j, k in [("thin", "min_share"), ("central", "median_share")]:
        for level, lo in (("low", 0), ("mid", 0.5), ("bed", -1)):
            CHOICES[j + level] = (raw[k], lo, None)
    perform(*sys.argv[1:])
