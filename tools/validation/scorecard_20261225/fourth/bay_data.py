"""Matched station series and the previous full-volume control. No scored level sets a boundary."""

import json
import sys
from functools import lru_cache
from unittest.mock import patch

import numpy as np
from benicia import WINDOWS, Trial, inputs
from collect import BAY, DATA
from more import ADDITIONAL
from port_chicago import boundary
from stage import interpolate
from support import save, stamp, stats, utc

DATES = {**BAY, **ADDITIONAL}
WEST = "11455820"
SITE = "11455780"
CFS = 0.028316846592


@lru_cache(None)
def load(key):
    return json.loads((DATA / (key + ".json")).read_bytes())


def pts(period, site, depth=None):
    if depth:
        meta = [p["properties"] for p in load("meta" + site)["features"]]
        (tag,) = [
            p["id"]
            for p in meta
            if p["computation_period_identifier"] == "Points"
            and p["sublocation_identifier"].startswith(depth)
        ]
    out = []
    for f in load(period + site)["features"]:
        p = f["properties"]
        assert p["monitoring_location_id"] == "USGS-" + site
        if depth and p["time_series_id"] != tag:
            continue
        assert (p["unit_of_measure"], p["parameter_code"]) == (
            ("uS/cm", "00095") if depth else ("ft^3/s", "00060")
        )
        if p["value"] is not None:
            out.append((stamp(p["time"]), float(p["value"])))
    return sorted(out)


def noaa(period, site):
    obs = load(period + site + "water_level")["data"]
    return [(stamp(x["t"]), float(x["v"])) for x in obs if x["v"]]


def tide(period, site, t):
    a, b = np.asarray(noaa(period, site)).T
    x, y = np.asarray(
        [
            (stamp(p["t"]), float(p["v"]))
            for p in load(period + site + "predictions")["predictions"]
        ]
    ).T
    assert a[0] <= t[0] + 900 and a[-1] >= t[-1] - 900 and max(np.diff(a)) <= 6 * 3600
    return np.interp(t, x, y) + np.interp(t, a, b - np.interp(a, x, y))


def mallard(period):
    from datetime import datetime, timezone

    rows = []
    for r in load(period + "MAL"):
        assert r["stationId"] == "MAL" and r["units"] == "uS/cm"
        if r.get("value") and 20 < float(r["value"]) < 65000:
            t = (
                datetime.strptime(r["date"][:16], "%Y-%m-%d %H:%M")
                .replace(tzinfo=timezone.utc)
                .timestamp()
                + 8 * 3600
            )
            rows.append((t, float(r["value"])))
    return sorted(rows)


def clock(period):
    a, e = DATES[period]
    return np.arange(stamp(a), stamp(e), 900)


SPIN = 384


def observations(period):
    return np.column_stack(
        [
            interpolate(pts(period, SITE, d), clock(period), 1800)
            for d in ("UPPER", "LOWER")
        ]
    )


def score(period, model):
    y = observations(period)[SPIN:]
    x = model[SPIN:]
    assert np.isfinite(x).all()
    out = {}
    for label, s in [("all", slice(None)), ("last5", slice(-480, None))]:
        out[label] = {
            k: stats(a[s], b[s])
            for k, a, b in [
                ("upper", y[:, 0], x[:, 0]),
                ("lower", y[:, 1], x[:, 1]),
                ("gradient", y[:, 1] - y[:, 0], x[:, 1] - x[:, 0]),
            ]
        }
    return out


def gaps(series, t):
    a = np.array(series)[:, 0]
    return int(max(a[0] - t[0], t[-1] - a[-1], max(np.diff(a))) / 60)


def control(period, mode="base"):
    from strait import profiles
    from vertical import fixed_areas, transfer

    b = inputs()
    a, e = DATES[period]
    middle = utc(stamp(a) + 4 * 86400)[:10]
    original = b.c28.fetch_noaa_wl

    def gauge(s, *args):
        if period in WINDOWS:
            raw = original(s, *args)
            return boundary(raw) if period == "flood" and s == "9414290" else raw
        return list(zip(clock(period), tide(period, s, clock(period)) - 0.969))

    def flow(s, *args):
        return pts(period, s)

    class Full(Trial):
        ocean_donor = True

        def sections(self, cells, faces, beds, widths):
            cells[:] = b.build_corridor_with_carquinez_trench(False)[0]
            if mode != "base":
                for i, row in profiles().items():
                    cells[i] = tuple(row["section"])
                self.section = cells[23]
                owner, face = map(
                    np.array,
                    zip(
                        *[(i, k) for k, f in enumerate(faces) for i in f[:2] if i >= 0]
                    ),
                )
                self.incident = (owner, face, np.bincount(owner))
                self.target = fixed_areas(cells, (5.0, 11.5))

        def sample(self, k, block):
            if mode in (
                "remap",
                "mixed",
                "overturn",
                "channel",
                "critical",
                "strain",
                "consistent",
                "bed",
            ):
                before = np.array(block.totals())[:2]
                if mode in ("consistent", "bed"):
                    # Use the same layer areas, interface heights and incident
                    # velocities for the shear estimate, then regrid the mixed column.
                    transfer(
                        block,
                        None,
                        900.0,
                        diffusion=True,
                        bed_only=mode == "bed",
                        incident=self.incident,
                        convect=True,
                        region=slice(18, 29),
                    )
                transfer(
                    block,
                    self.target,
                    900.0,
                    diffusion=mode in ("mixed", "channel", "critical", "strain"),
                    region=slice(18, 24 if mode == "channel" else 29),
                    incident=self.incident
                    if mode in ("channel", "critical", "strain")
                    else None,
                    convect=mode in ("overturn", "channel", "critical", "strain"),
                    critical=mode == "critical",
                    strain=mode == "strain",
                )
                err = np.abs((np.array(block.totals())[:2] - before) / before)
                self.maximum = np.maximum(self.maximum, err)
            super().sample(k, block)

    trial = Full("level")
    trial.maximum = np.zeros(2)
    # Keep identical width-weighted reconstruction to the third review.
    section = b.build_corridor_with_carquinez_trench(True)[0][23]
    with (
        patch.object(b.c28, "fetch_noaa_wl", gauge),
        patch.object(b, "fetch_usgs_benicia_dual_ec", return_value=([], [])),
        patch.object(b, "fetch_cdec_ec", return_value=[]),
        patch.object(
            b,
            "fetch_usgs_unfiltered_00060",
            b.fetch_usgs_unfiltered_00060 if period in WINDOWS else flow,
        ),
    ):
        b.run_coupled_hydraulics(a, middle, e, True, 0, experiment=trial)
    model = []
    if mode != "base":
        section = trial.section
    for row in trial.columns:
        z, s, _ = row[5]
        model.append(
            [
                b.psu2ec(
                    b.layered.sample_p1_profile(
                        z,
                        s,
                        (
                            z[-1] + sigma * (z[0] - z[-1])
                            if mode == "base"
                            else -0.794 - sigma
                        ),
                        section_z=section[0],
                        section_w=section[1],
                    )
                )
                for sigma in (
                    (b.SIGMA_UP, b.SIGMA_LO)
                    if mode == "base"
                    else (24.4 - 71 * 0.3048, 24.4 - 19 * 0.3048)
                )
            ]
        )
    out = score(period, np.array(model))
    if mode != "base":
        out["max_remap_relative_error"] = trial.maximum
    return out


if __name__ == "__main__":
    for k in sys.argv[1:]:
        mode, _, k = k.rpartition("/")
        mode = mode or "base"
        r = control(k, mode)
        print(k, r["all"], flush=True)
        save(mode + "_" + k, r)
