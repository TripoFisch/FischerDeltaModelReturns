"""Replay the original Bonnet Carré opening on the corrected channels."""

from functools import partial
from pathlib import Path
import json
import sys
from routes import MS, REGIONS, apply, original
import spillway


def main():
    records, _ = spillway.load()
    choices = {
        "control": [],
        **{name: [name] for name in REGIONS[MS]},
        "combined": REGIONS[MS],
    }
    if len(sys.argv) > 2:
        choices = {"selection": sys.argv[2:]}
    result = {}

    def baseline(cfg, built, selection):
        built.clear()
        built.update(original(MS))
        apply(cfg, built, selection)

    for key, names in choices.items():
        x = spillway.run(
            records, reshape=partial(baseline, selection=names), kind="crests"
        )
        phases = {
            k: {j: v[j]["rmse"] for j in ("belle_m3s", "lake_m")}
            for k, v in x["phases"].items()
        }
        result[key] = {"peak_m3s": x["peak_m3s"], "phases": phases}
        print(
            key,
            x["peak_m3s"],
            [round(v["belle_m3s"]) for v in phases.values()],
            flush=True,
        )
    Path(sys.argv[1]).write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    main()
