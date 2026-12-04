"""Quantify the documented regulation omitted from the Dry Creek runoff test.

This is a source/scale audit, not a reconstruction of event releases. It must
not turn historical monthly means or a December storage report into an earlier
forecast boundary. All rainfall calculations use the gauge-basin average as
an explicitly uniform-rain scenario, not measured reservoir inflow or a bound.
"""

import argparse
import gzip
import hashlib
import json
from pathlib import Path

ACRE_FOOT_M3 = 43560 * 0.3048 ** 3
SQUARE_MILE_KM2 = 1.609344 ** 2


def audit(evidence, inputs):
    area = evidence["gauge_catchment_km2"]
    controlled_area = evidence["dam_catchment_sqmi"] * SQUARE_MILE_KM2
    capacity = evidence["capacity_acre_ft"] * ACRE_FOOT_M3
    storage = evidence["historical_storage_acre_ft_by_month"]
    live = evidence["dated_storage"]
    scenarios = []
    for window in inputs["windows"]:
        first = (window["start"] - window["spin_start"]) // 3600
        hours = (window["end"] - window["start"]) // 3600
        rain = sum(window["rain_mm"][first:first + hours])
        scenarios.append({"name": window["name"], "supported_forcing_hours": hours,
                          "basin_average_rain_mm": rain,
                          "uniform_rain_over_dam_catchment_m3": rain * controlled_area * 1000,
                          "interpretation": "Scale scenario only; excludes infiltration, ET, spatial rainfall differences, imports and operations. Not reservoir inflow or gauge-flow correction."})
    return {"schema": 1, "classification": "Documented regulation and identifiability audit; no forecast or fitted release",
            "controlled_area_km2": controlled_area, "controlled_fraction": controlled_area / area,
            "capacity_m3": capacity,
            "range_of_historical_monthly_mean_storage_m3": (max(storage) - min(storage)) * ACRE_FOOT_M3,
            "dated_storage": {**live, "storage_m3": live["acre_ft"] * ACRE_FOOT_M3,
                              "remaining_capacity_m3": capacity - live["acre_ft"] * ACRE_FOOT_M3},
            "historical_january_downstream_volume_m3": evidence["historical_release_acre_ft_by_month"][0] * ACRE_FOOT_M3,
            "historical_november_downstream_volume_m3": evidence["historical_release_acre_ft_by_month"][10] * ACRE_FOOT_M3,
            "rain_scale_scenarios": scenarios,
            "not_identified": ["2026 event-specific release, import and diversion series",
                               "January/February event reservoir storage changes",
                               "groundwater recession separated from operating releases",
                               "actual rainfall over the reservoir subcatchment",
                               "downstream creek irrigation withdrawals, returns and channel exchange/storage"],
            "historical_monthly_values_status": evidence["historical_monthly_values_status"],
            "meter_accounting": evidence["meter_accounting"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("inputs_gz", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = audit(json.loads(args.evidence.read_bytes()), json.loads(gzip.decompress(args.inputs_gz.read_bytes())))
    result["input_sha256"] = {path.as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in (args.evidence, args.inputs_gz)}
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8", newline="\n")
