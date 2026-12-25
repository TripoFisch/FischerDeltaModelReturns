"""Run each benchmark in a fresh process so that historical module globals cannot leak."""

import argparse
import subprocess
import sys

from support import HERE, experiment, save

CASES = "rect slot form sharp sharp_ri shear sill sill_ri entrain c134".split()
TASKS = {
    "mississippi": [["mississippi.py"]],
    "bosporus": [["bosporus.py"]],
    "benicia": [
        [
            "benicia.py",
            *[f"{season}:{case}" for season in ("flood", "autumn") for case in CASES],
            "flood:narrow",
        ]
    ],
    "lekhaven": [["lekhaven.py"]],
    "lake658": [["rerun.py", "--fish"]],
    "tides": [
        ["stage.py", "columbia"],
        ["stage.py", "puget-sound"],
        ["stage.py", "paired"],
    ],
    "transport": [["transport.py"], ["skagit.py"]],
    "zeeland": [["zeeland.py"]],
    "newyork": [["newyork_base.py"], ["kills.py"], ["raritan.py"]],
    "newark": [["newark.py"]],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("groups", nargs="*", help=", ".join(TASKS))
    parser.add_argument("--fish", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.fish:
        mod = experiment(132)
        save(
            "lake658",
            mod.run_followup3_lake658_equal_fish_recaptures_and_whitefish_chaoborus(
                factorial=True
            ),
        )
        return
    for group in args.groups or TASKS:
        if group not in TASKS:
            parser.error("Unknown group " + group)
        for script, *options in TASKS[group]:
            subprocess.run(
                [sys.executable, "-X", "utf8", str(HERE / script), *options], check=True
            )


if __name__ == "__main__":
    main()
