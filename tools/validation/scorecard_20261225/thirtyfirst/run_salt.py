"""Replay the selected configuration on the original tide, water and ledger."""

from pathlib import Path
import sys
import tomllib

# The same driver, issue windows and lagged Grizzly observations apply.
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "thirtieth"))
from reproduce import run


if __name__ == "__main__":
    import json
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("region", "case", "ledger", "work"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    config = tomllib.loads((args.region / "dsm2.toml").read_text(encoding="utf-8"))
    assert config["shadow"]["salt_start"] == json.loads(
        (ROOT / "inventory.json").read_bytes()
    )["settings"]
    run(**vars(args))
