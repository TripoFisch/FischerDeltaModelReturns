"""Stage a private native identity package without publishing it."""
import argparse
import json
from pathlib import Path

from .stage import stage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--link-unchanged", action="store_true",
                        help="share only immutable files on a single filesystem")
    args = parser.parse_args()
    result = stage(args.source, args.destination, link_unchanged=args.link_unchanged)
    print(json.dumps(result, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
