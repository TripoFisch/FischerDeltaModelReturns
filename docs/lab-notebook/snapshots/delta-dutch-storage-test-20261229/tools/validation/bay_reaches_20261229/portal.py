"""Recheck solver transfer at Dutch Slough using the same time and position."""

import sys
from unittest.mock import patch
import coupled
from tidal_patch import trial, creator
from sherman import SCR, HERE, save
import numpy as np


def run(c, arm):
    # Retain 274 on top of the full set of diagnostic channels. Preserve the
    # original pilot and its records under their own name.
    code = {"portwide": "westland", "porttop": "tidaltop", "portten": "skinny"}[arm]

    def make(c, a):
        if code == "skinny":
            from narrow_grid import inlet

            return inlet(c, a)
        return creator(c, code)

    with patch.object(coupled, "NUMS", (*coupled.NUMS, 274)):
        trial(c, arm, make)
    compare(c, arm)


def compare(c, arm):
    if arm == "portwide" and c == "oct03":
        for suffix in ("", "-water"):
            with (
                np.load(SCR / (c + "-westland" + suffix + ".npz")) as ref,
                np.load(SCR / (c + "-portwide" + suffix + ".npz")) as new,
            ):
                for k in ref:
                    value = new[k]
                    if suffix and k in ("keys", "initial"):
                        value = value[:-1]
                    if suffix and k in ("volume", "flux"):
                        value = value[:, :-1]
                    np.testing.assert_array_equal(ref[k], value)
        print("unchanged results at archived stations")


if __name__ == "__main__":
    run(*sys.argv[1:])
