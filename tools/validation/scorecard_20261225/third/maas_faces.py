"""Use face-to-cell distances at both ports, and check the initial saline wedge."""

from unittest.mock import patch

import fdmr_py
import numpy as np
from lekhaven import replay
from maas import geometry
from support import save


def run(endpoint=None):
    cells, i = geometry(endpoint=endpoint)
    constructor = fdmr_py.Layered
    results = {}
    for case in ("faces", "fresh") if endpoint else ("faces", "fresh", "salt"):

        def create(c, faces, *args, case=case, **kw):
            for j in (0, -1):
                a, b, dx, *rest = faces[j]
                faces[j] = (a, b, dx / 2, *rest)
            b = constructor(c, faces, *args, **kw)
            if case == "faces":
                return b

            class Proxy:
                def __getattr__(self, attr):
                    return getattr(b, attr)

                def set_still(self, z, levels, s):
                    # Initial-condition end members. No salinity observations
                    # at the validation site or other interior data.
                    return b.set_still(
                        z, levels, [0.16] * 3 if case == "fresh" else [25.0] * 3
                    )

            return Proxy()

        scores = {}
        with patch.object(fdmr_py, "Layered", create):
            for period in ("oct", "pia", "autumn"):
                r = replay(period, True, True, corridor=cells, site=i)
                scores[period] = r
                print(
                    case,
                    period,
                    np.rint([v["rmse"] for v in r["scores"].values()]),
                    flush=True,
                )
        results[case] = scores
    if endpoint:
        results["length_m"] = len(cells) * cells[0][-1]
    save("boerengat" if endpoint else "maas_faces", results)


if __name__ == "__main__":
    import sys

    import lekhaven

    if "near" in sys.argv:
        with patch.object(lekhaven, "UPSTREAM", "rotterdam.nieuwemaas.boerengat"):
            run(lekhaven.UPSTREAM)
    else:
        run()
