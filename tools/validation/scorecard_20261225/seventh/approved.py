"""Run only the method that passed its reserved-window checks."""

import sys

import fresh
import rebound
from support import save

import flush
import front
import unseen
from gates import HERE, NEW, PERIODS, read


def run(site, period):
    region = {"rotterdam": "nl", "benicia": "bay"}[site]
    method = read("decisions", HERE / "evidence")["preferred"][site]
    if period in NEW[region]:
        if region == "nl" and method == "local":
            raise ValueError("The reserved periods have not been released.")
        return unseen.replay(region, period, method)
    if period not in PERIODS[region]:
        raise ValueError(period)
    if region == "nl":
        return front.run(period, method)
    if method == "energy":
        if period in fresh.BAY:
            with fresh.using("bay"):
                return rebound.run(period, method)
        return rebound.run(period, method)
    return flush.run(period, method)


if __name__ == "__main__":
    site, period = sys.argv[1:]
    result = run(site, period)
    save(f"approved_{site}_{period}", result)
    print(
        {
            k: row["rmse"]
            for k, row in result.get("all", result.get("scores", {})).items()
        }
    )
