"""C130 release with archived NOAA tides, met and USGS daily measurements."""

import json
from unittest.mock import patch

from support import DATA, experiment, save, stamp


def raw(name):
    return json.loads((DATA / "more" / (name + ".json")).read_bytes())


def july_tide(site, *args, **kwargs):
    rows = raw("water_level" + site + "_20020711")["data"]
    return [(stamp(r["t"]), float(r["v"])) for r in rows if r["v"]]


def wind(site, *args):
    return [
        (stamp(r["t"]), float(r["s"]))
        for r in raw("wind" + site + "_20020711")["data"]
        if r["s"]
    ]


def flow(sid, first, last, default):
    if (
        sid == "01302020"
    ):  # No daily series for Bronx in July 2002, same documented fallback.
        return [(stamp(first), default), (stamp(last), default)]
    pts = []
    for f in raw("q02" + sid)["features"]:
        p = f["properties"]
        if p["unit_of_measure"] != "ft^3/s":
            raise ValueError("wrong unit")
        if p["value"]:
            pts.append((stamp(p["time"]) + 43200, 0.028316846592 * float(p["value"])))
    return sorted(pts)


def main():
    b = experiment(130)
    out = {}
    with (
        patch.object(b.c96, "fetch_noaa_coops", july_tide),
        patch.object(b.c119.c106_mod, "fetch_noaa_met_wind", wind),
        patch.object(b.c119.c106_mod, "fetch_usgs_nwis_dv_m3s", flow),
    ):
        for arm, pulse in [("legacy_pulse", True), ("measured_daily", False)]:
            hyd = b._build_ny_hydraulics_with_ak_option(
                "2002-07-11",
                "2002-07-29",
                dt=300,
                passaic_storm=pulse,
                ak_north_conveyance_fix=False,
            )
            for legacy, boost in (
                [(True, False)]
                if pulse
                else [(True, False), (False, False), (False, True)]
            ):
                key = arm + ("" if legacy else "_north") + ("_shear" if boost else "")
                result = b._evaluate_newark_domain_and_front(
                    hyd, key, ak_baroclinic_boost=boost, legacy_release=legacy
                )
                out[key] = result
                print(
                    key,
                    result["surface_1_2m_11day_transect_rmse"],
                    result["domain_comparison_flushing_per_day"][
                        "caplow_18box_full_domain"
                    ],
                    flush=True,
                )
        save("newark", out)


if __name__ == "__main__":
    main()
