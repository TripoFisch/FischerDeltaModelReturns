"""Use the same state event request for the independently selected downstream stations."""
from pathlib import Path
import sys

import get_inflow
import meter_audit

SITES = ("MIR","RYF","SGG")


def fetch(folder):
    prior = get_inflow.STATIONS
    try:
        get_inflow.STATIONS = SITES
        get_inflow.fetch(folder)
    finally:
        get_inflow.STATIONS = prior


def parse(rows,t):
    prior = meter_audit.SITES
    try:
        meter_audit.SITES = SITES
        return meter_audit.parse(rows,t)
    finally:
        meter_audit.SITES = prior


if __name__=="__main__":
    fetch(Path(sys.argv[1]))
