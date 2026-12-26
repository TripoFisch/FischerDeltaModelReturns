"""Current reversal at the Benicia bridge."""

import sys
from unittest.mock import patch

import benicia
import numpy as np
import secondrise
from support import save

from period13 import OLD, source


def run(p, method):
    engine = benicia.inputs().fdmr_py
    original = engine.Layered
    flags = method.split("-")

    def build(cells, faces, *a, **kw):
        b = original(cells, faces, *a, **kw)
        strength = next((int(m[4:]) * 1e-4 for m in flags if m.startswith("brak")), 0)
        if strength:
            start, stop = (18, 29)
            if "mouth" in flags:
                start, stop = 18, 21
            if "crossing" in flags:
                start, stop = 22, 25
            if "approach" in flags:
                start, stop = 19, 23
            if "sound" in flags:
                start, stop = 9, 18
            fixed = np.array(
                [strength if start <= j < stop else 0 for j in range(len(faces))]
            )
            if {"growing", "outflow", "unstable", "inland", "lagged", "recent"} & set(
                flags
            ):

                class Shear:
                    last = np.zeros(len(faces))
                    stress = np.zeros(len(faces))

                    def __getattr__(self, k):
                        return getattr(b, k)

                    def advance(self, *args, **kw):
                        u = np.array(b.velocities())
                        q = np.array(b.flows())
                        w = u[:, 2]
                        opposed = (u[:, 1] < 0) & (w > 0)
                        factor = opposed.astype(float)
                        if "growing" in flags:
                            factor *= w > self.last
                        if "outflow" in flags:
                            factor *= q.sum(axis=1) < 0
                        if "recent" in flags:
                            factor *= (w - self.last) > 0
                            factor = np.maximum(
                                self.stress * np.exp(-args[0] / 3600), factor
                            )
                        if "unstable" in flags:
                            z = np.array(b.levels())
                            sal = np.array(b.salinities())
                            ri = (
                                0.0074556
                                * np.maximum(0, sal[:, 2] - sal[:, 1])
                                * 0.5
                                * (z[:, 1] - z[:, 3])
                            )
                            for j in range(start, stop):
                                i, k = faces[j][:2]
                                factor[j] *= max(
                                    0.0,
                                    1
                                    - 2
                                    * (ri[i] + ri[k])
                                    / ((w[j] - u[j, 1]) ** 2 + 1e-4),
                                )
                        if "lagged" in flags:
                            factor += (self.stress - factor) * np.exp(-args[0] / 3600)
                        self.stress = factor
                        self.last = w
                        b.set_reversal_drag((factor * fixed).tolist())
                        return b.advance(*args, **kw)

                return Shear()
            b.set_reversal_drag(fixed.tolist())
        return b

    with (
        patch.object(engine, "Layered", build),
        patch.object(secondrise, "source", source),
    ):
        r = secondrise.run(p, method)
    r["trial"] = method
    return r


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [v for v in sys.argv[2:] if v != "trace"] or OLD["bay"]:
        r = run(p, method)
        print(method, p, [round(x["rmse"]) for x in r["all"].values()], flush=True)
        save(f"bay_{method}_{p}", r)
