"""Use the moving front and signed flow to test unresolved along-channel dispersion."""

import sys
from unittest.mock import patch

import benicia
import exchange17
from support import save

from period18 import OLD, source

GEOMETRY = {
    "plain": "current",
    "west": "flank.11+flood-100",
    "mid": "flank.5+flood-100",
    "all": "jet-100",
    "half": "flank.11+flood-50",
    "pair": "flank.11+both-100",
    "east": "flank.11-100",
    "free": "free+flood-100",
    "toe": "flank.13+flood-100",
    "ridge": "flank.9+flood-100",
}


def run(p, method):
    with patch.object(exchange17, "source", source):
        if method == "current":
            return exchange17.run(p, method)
        geo, rule, value = method.split("-")
        geo, _, path = geo.partition(".")
        size = float(value)
        diag = {
            "steps": 0,
            "active": 0,
            "minimum": 320.0,
            "maximum": 0.0,
            "length_sum": 0.0,
        }
        hardware = benicia.inputs().fdmr_py
        original = hardware.Layered

        def build(cells, faces, *args, **kwargs):
            if rule == "drag":
                kwargs["interfacial"] = size / 1.0e6
            return original(cells, faces, *args, **kwargs)

        sample = benicia.Trial.sample

        def update(self, k, block):
            sample(self, k, block)
            q = block.flows()
            s = block.salinities()
            # Both approach faces, sampled before advancing the next interval.
            bulk = sum(sum(r) for r in q[23:25])
            bed = q[23][2] + q[24][2]
            scale = sum(abs(x) for r in q[23:25] for x in r)
            if rule == "fixed":
                factor = 1.0
            elif rule == "ebb":
                factor = float(bulk < 0)
            elif rule == "counter":
                factor = float(bulk < 0 < bed)
            elif rule == "front":
                factor = max(0.0, (s[22][2] - s[24][2]) / max(s[22][2], 0.14))
            elif rule == "export":
                factor = min(1.0, max(0.0, -bulk / max(scale, 1.0)))
            elif rule == "bed":
                factor = float(bed < 0)
            elif rule == "out":
                factor = float(bulk < 0 and bed < 0)
            elif rule == "return":
                factor = float(bulk > 0 > bed)
            elif rule == "reverse":
                # Strong export over opposing bottom flow suppresses exchange
                # between the two salt reservoirs across the shoal.
                factor = (
                    max(0.0, -bulk) / max(1.0, abs(bulk) + abs(bed)) if bed > 0 else 0.0
                )
            elif rule == "both":
                factor = float(max(q[23][2], q[24][2]) < 0)
            elif rule == "seaward":
                factor = float(q[23][2] < 0)
            elif rule == "landward":
                factor = float(q[24][2] < 0)
            elif rule == "drag":
                factor = 0.0
            else:
                raise ValueError(rule)
            length = 320.0 + (size - 320.0) * factor
            block.set_dispersion_length(length)
            diag["active"] += int(length != 320.0)
            diag["minimum"] = min(length, diag["minimum"])
            diag["maximum"] = max(length, diag["maximum"])
            diag["length_sum"] += length
            diag["steps"] += 1

        # Sensitivity to the vertical path of entrainment. Keep the
        # incoming-volume and work limits of the sill experiment.
        original_rotate = exchange17.exchange16.rotate

        def rotate(a, s, i, j, dv):
            if i == 0 and j == 2 and path:
                if path == "step":
                    original_rotate(a, s, 0, 1, dv)
                elif path == "split":
                    original_rotate(a, s, 0, 1, dv / 2)
                    original_rotate(a, s, 1, 2, dv / 2)
                elif path != "mid":
                    raise ValueError(path)
                return
            original_rotate(a, s, i, j, dv)

        with (
            patch.object(exchange17.exchange16, "rotate", rotate),
            patch.object(hardware, "Layered", build),
            patch.object(benicia.Trial, "sample", update),
        ):
            r = exchange17.run(p, GEOMETRY[geo])
        assert diag["steps"] == 1728
        return dict(r, trial=method, evacuation=diag)


if __name__ == "__main__":
    for p in [p for p in sys.argv[2:] if p != "trace"] or OLD["bay"]:
        save("bay_" + sys.argv[1] + "_" + p, run(p, sys.argv[1]))
