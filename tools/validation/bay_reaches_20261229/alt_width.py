"""Independent optical mask widths. Use original geometry, initial salt and solver checks."""

from corridor import WIDEN, launch_wide, sys, Path, json

if __name__ == "__main__":
    raw = json.loads((Path(__file__).parent / "corridor.json").read_text())
    WIDEN.update(
        strictmin=raw["strong"]["min_share"],
        strictcut=raw["strong"]["median_share"],
        classcut=raw["water"]["median_share"],
    )
    launch_wide(*sys.argv[1:])
