"""Describe spin-up conditions without consulting the scoring station."""

from unittest.mock import patch

import numpy as np
import rhine
from support import save

import period13
import reopen
import winter
from period13 import NEW, OLD


def check():
    records = {}
    old = rhine.forcing

    class Done(Exception):
        pass

    def background(p, t):
        try:
            h, *_ = old(p, t)
        except ValueError as err:
            if err.args[0][0] != "coverage":
                raise
            records[p] = {"missing": err.args[0][1].tolist()}
            raise Done() from None
        series = rhine.interpolate(rhine.gauge(p, rhine.BRB, -250), t, 600)[:288]
        records[p] = {
            "bridge_max": float(np.nanmax(series))
            if np.isfinite(series).any()
            else None,
            "valid": int(np.isfinite(series).sum()),
            "deep_mean": float(h[4, :288].mean()),
        }
        raise Done()

    with patch.object(rhine, "forcing", background):
        for p in OLD["nl"] + NEW["nl"]:
            try:
                reopen.run(p, "current")
            except Done:
                pass
        with patch.object(period13, "NL", winter.DATES):
            for p in winter.DATES:
                try:
                    reopen.run(p, "current")
                except Done:
                    pass
    save("regime", records)


if __name__ == "__main__":
    check()
