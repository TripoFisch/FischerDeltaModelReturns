"""Isolate the historical survey cutoff question using synthetic data only."""

from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from fdmr_plugins.river_routing import fields
from fdmr_runner import publish
from fdmr_store import ChannelMeasurement, Store

from sv_measure import STARTS
from sv_routes import routes
from sv_sources import save


def observations(t, multiplier):
    # Geometry doubles at identical discharge at later visits. The test
    # asks only whether the historical fit can see these later surveys.
    return [
        ChannelMeasurement(
            t + 86400 * i,
            float(q),
            float(2 * q**0.55 * multiplier),
            float(4 * q**0.2),
            None,
        )
        for i, q in enumerate(np.geomspace(1.0, 100.0, 16))
    ]


def shape_values(g, c, method, rows, cut, include_later):
    site = g.place_site
    db = Store()
    try:
        kept = list(rows) if include_later else [m for m in rows if m.t < cut]
        db.put_channel_measurements("usgs", site, kept)

        def callback(s):
            assert s == site
            return db.channel_measurements("usgs", s)

        x = fields.fit_shapes([g], c, callback, method, now=cut)
        # Set the clock only in this isolated synthetic wrapper test.
        with patch.object(fields, "time", SimpleNamespace(time=lambda: cut)):
            y = publish.fit_shapes([g], c, db, method)
        return {"fields": x[g.site].area(10.0), "publisher": y[g.site].area(10.0)}
    finally:
        db.close()


def run():
    cut = STARTS[2023]
    before = observations(STARTS[2021], 1.0)
    after = observations(STARTS[2024], 2.0)
    gs, c, method = routes()["river"]
    g = gs[0]
    comp = {}
    for scenario, rows, include in (
        ("original", before, False),
        ("all", before + after, True),
        ("cropped", before + after, False),
    ):
        comp[scenario] = shape_values(g, c, method, rows, cut, include)
    assert comp["original"] == comp["cropped"]
    for m in ("publisher", "fields"):
        comp["ratio_" + m] = comp["all"][m] / comp["cropped"][m]
    return comp


if __name__ == "__main__":
    exp = run()
    print(exp)
    save("synthetic-cutoff", exp)
