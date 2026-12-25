"""Preferred retrospective salinity replays. Separate from operational forecasting."""

import argparse

from external import inputs
from flushing import trial
from rhine import simulate
from support import save
from verify_fifth import BAY, NEW_BAY, NEW_NL, NL

METHODS = {"rotterdam": ("local", NL + NEW_NL), "benicia": ("column", BAY + NEW_BAY)}


def replay(site, period):
    method, periods = METHODS[site]
    if period not in periods:
        raise ValueError(f"Choose a supported {site} period from {periods}")
    with inputs():
        result = (
            simulate(period, method) if site == "rotterdam" else trial(period, method)
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", choices=METHODS)
    parser.add_argument("period", help="Use a date key from the review")
    args = parser.parse_args()
    result = replay(args.site, args.period)
    print(
        "RMSE",
        {k: v["rmse"] for k, v in result.get("scores", result.get("all")).items()},
    )
    save(f"preferred_{args.site}_{args.period}", result)
