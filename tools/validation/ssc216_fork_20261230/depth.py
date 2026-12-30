"""Read nominal sample depths and metadata for the already paired lab records."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
import replay
import score

HERE = Path(__file__).resolve().parent
FT_M = 0.3048
MOUNT = (71.0, 19.0)
FIELDS = (
    "ActivityLocation_Latitude",
    "ActivityLocation_Longitude",
    "ActivityLocation_LatitudeStandardized",
    "ActivityLocation_LongitudeStandardized",
    "Activity_BottomDepthSamplingComponent",
    "Activity_BottomDepthAltitudeReferencePoint",
    "Activity_ActivityRelativeDepth",
    "Activity_TopDepthMeasure",
    "Activity_BottomDepthMeasure",
    "ResultDepthHeight_Measure",
    "ResultDepthHeight_AltitudeReferencePoint",
    "ResultDepthHeight_SamplingPointPlaceInSeries",
)


def summarize(ft):
    if (
        ft.shape[1] != 2
        or len(ft) == 0
        or not np.isfinite(ft).all()
        or np.any(ft[:, 0] >= ft[:, 1])
    ):
        raise ValueError("Unknown sample pairing")
    depths = ft + MOUNT
    gap = ft[:, 1] - ft[:, 0]

    def band(v):
        return np.percentile(v, [0, 25, 50, 75, 100]).tolist()

    return {
        "pairs": len(ft),
        "upper_ft": band(ft[:, 0]),
        "lower_ft": band(ft[:, 1]),
        "difference_ft": band(gap),
        "within_1ft": int((abs(gap - 52) <= 1).sum()),
        "if_surface_total_m_upper": band(depths[:, 0] * FT_M),
        "if_surface_total_m_lower": band(depths[:, 1] * FT_M),
        "if_surface_total_m_disagreement": band(
            abs(depths[:, 0] - depths[:, 1]) * FT_M
        ),
    }


def run(file):
    geo = json.loads((HERE / "results.json").read_bytes())["geometry"]
    if replay.digest(file) != geo["files"]["11455780.csv"]:
        raise ValueError("Unexpected source")
    pairs = [
        p
        for p in score.pairs(score.read_samples()[score.BEN])
        if abs((p[0]["time"] - p[1]["time"]).total_seconds()) <= 900
    ]
    eligible = {r["id"]: float(r["ft"]) for x in pairs for r in x}
    if len(eligible) != 92 or len(pairs) != 46:
        raise ValueError("Sample file changed")
    with file.open() as stream:
        keep = [
            r
            for r in csv.DictReader(stream)
            if r["Result_MeasureIdentifier"] in eligible
        ]
    reference = json.loads(
        (HERE.parent / "ssc216_section_20261230/results.json").read_bytes()
    )
    if len(keep) != len(eligible) or set(eligible) != {
        r["Result_MeasureIdentifier"] for r in keep
    }:
        raise ValueError("Sample coverage")
    for r in keep:
        if (
            r["Location_Identifier"] != "USGS-" + score.BEN
            or r["USGSpcode"] != "80154"
            or r["Activity_DepthHeightMeasureUnit"] != "ft"
            or [float(r["Location_" + k]) for k in ("Longitude", "Latitude")]
            != reference["station"]
            or float(r["Activity_DepthHeightMeasure"])
            != eligible[r["Result_MeasureIdentifier"]]
        ):
            raise ValueError("Station, units or depth changed")
    counts = {k: sum(bool(r[k].strip()) for r in keep) for k in FIELDS}
    if any(counts.values()):
        raise ValueError(
            "Resolve newly located metadata before interpreting sample depths"
        )
    ft = np.array([[float(r["ft"]) for r in p] for p in pairs])
    warm = np.array([p[0]["warm"] for p in pairs])
    exposure = {}
    for level, entry in geo["cuts"].items():
        rows = exposure[level] = {}
        for radius, band in entry["monitor"].items():
            r = "nearest" if float(radius) < 10 else radius
            hi = band["depth_m"][-1]
            rows[r] = {
                "max_terrain_depth_m": hi,
                "pairs_both_within_maximum_if_surface": int(
                    ((ft + MOUNT) * FT_M <= hi).all(axis=1).sum()
                ),
                "pairs_sample_separation_within_maximum": int(
                    (ft[:, 1] - ft[:, 0] <= hi / FT_M).sum()
                ),
            }
    return {
        "file_sha256": replay.digest(file),
        "nominal_ft": MOUNT,
        "metadata_available": counts,
        "groups": {
            "all": summarize(ft),
            "warm": summarize(ft[warm]),
            "cool": summarize(ft[~warm]),
        },
        "scenario_only": exposure,
    }


if __name__ == "__main__":
    data = run(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    for key, row in data["groups"].items():
        print(
            key,
            row["pairs"],
            row["within_1ft"],
            row["difference_ft"],
            row["if_surface_total_m_lower"],
        )
    for level, entry in data["scenario_only"].items():
        print(
            level,
            [
                (
                    k,
                    round(v["max_terrain_depth_m"], 2),
                    v["pairs_both_within_maximum_if_surface"],
                )
                for k, v in entry.items()
            ],
        )
