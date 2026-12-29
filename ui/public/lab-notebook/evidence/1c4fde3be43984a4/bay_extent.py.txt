"""Read the final extended Bay geometry. Keep the original short-box guard."""

from pathlib import Path
from unittest.mock import patch

import numpy as np
import prism_domain as domain

import route

GRID = domain.EXTENDED


def source():
    short = route.source()
    with patch.object(domain, "STORE", route.old.ATLAS):
        survey = domain.bed(None)
    for k in ("depth", "wet"):
        np.testing.assert_array_equal(
            domain.restrict(domain.SHORT, survey[k]), short[k]
        )
    mask, limits, gate, east = domain.contact(
        GRID, survey["depth"], survey["wet"], False
    )
    assert limits["gate_segments"] == 1 and limits["ocean_leak"] == 0
    assert gate.any() and east.any() and not mask[:, 0].any()
    assert all(route.old.survey(k)[0]["ids"].shape == mask.shape for k in route.PAIR)
    survey.update(gate=gate, east=east, connected=mask, contact=limits)
    return survey


def run():
    assert not Path("domain.json").exists()
    lock = route.frozen("domain")
    report = route.frozen("paths")
    data = source()

    def connected(pixels):
        np.testing.assert_array_equal(
            pixels, np.isfinite(data["depth"]) & (data["depth"] > 0.1)
        )
        return data["connected"], data["contact"]

    def segments(depth, ids, gate, east, k):
        return domain.join(GRID, ids, depth, gate, east, k)

    with (
        patch.object(route, "source", return_value=data),
        patch.object(route.mesh, "connected", connected),
        patch.object(route.mesh, "segments", segments),
    ):
        route.run()
    for tag in route.PAIR:
        owner = route.load(tag)["owner"]
        rows, cols = np.nonzero(owner[:, : GRID.gate_index] >= 0)
        if rows.size:
            assert np.min(GRID.geo(rows, cols)[1]) >= 37.85
    route.save(
        "domain",
        {
            "lock": lock,
            "prior": report,
            "paths": route.sha(Path("paths.json")),
            "extended": route.sha(route.old.ATLAS / "extended.npz"),
            "geometry": route.sha(route.old.PRISM / "geometry.json"),
            "module": route.sha(Path(domain.__file__)),
            "contact": data["contact"],
            "first_attempt": "route.py line 157, prism_mesh.py line 102. Empty west-column assertion stopped the short rectangle before assignment.",
        },
    )


if __name__ == "__main__":
    run()
