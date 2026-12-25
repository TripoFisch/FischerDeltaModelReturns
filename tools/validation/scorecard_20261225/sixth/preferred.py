"""Public entry point for the approved historical salt benchmark only."""

import sys

import rhine
from external import inputs
from support import save

import rebound
import wedge
from evaluate import BAY, HERE, NEW, NL, read
from fresh import using


def simulate(site, period):
    region = {"benicia": "bay", "rotterdam": "nl"}[site]
    selection = read("decisions", HERE / "evidence")["preferred"][site]
    allowed = BAY if region == "bay" else NL
    if selection != ("column" if region == "bay" else "local"):
        allowed += NEW[region]
    if period not in allowed:
        raise ValueError(f"Choose a supported period from {allowed}")

    def model():
        if region == "bay":
            return rebound.run(period, selection)
        if selection == "local":
            with inputs():
                return rhine.simulate(period, selection)
        return wedge.run(period, selection)

    if period in NEW[region]:
        with using(region):
            return model()
    return model()


if __name__ == "__main__":
    site, p = sys.argv[1:]
    r = simulate(site, p)
    print({k: v["rmse"] for k, v in r.get("scores", r.get("all", {})).items()})
    save(f"preferred_{site}_{p}", r)
