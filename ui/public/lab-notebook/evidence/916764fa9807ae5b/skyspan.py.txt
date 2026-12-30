"""Audit time coverage from pre-issue weather listings and paired readings."""

import json
import os
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
from pondchannels import ARCHIVE, connect, matched
from run_weather import FIELDS, KEYS, PREVIOUS, archive, cross, digest, partial, read


def released(folder, cycle, hours, issue):
    run = datetime.fromtimestamp(cycle, UTC)
    report = {}
    for group, prefix, suffix in (
        ("0p25", "pgrb2.0p25.f", ""),
        ("surface", "sfluxgrbf", ".grib2"),
    ):
        path = folder / f"{run:%Y%m%d%H}-{group}.xml"
        root = ET.parse(path)
        values = {e.findtext("{*}Key"): e for e in root.findall("{*}Contents")}
        stamps = []
        for k in hours:
            for ext in ("", ".idx"):
                label = f"gfs.{run:%Y%m%d/%H}/atmos/gfs.t{run:%H}z.{prefix}{k:03}{suffix}{ext}"
                row = values[label]
                stamp = int(
                    datetime.fromisoformat(row.findtext("{*}LastModified")).timestamp()
                )
                assert stamp < issue and int(row.findtext("{*}Size")) > 0
                stamps.append(stamp)
        report[group] = {
            "sha256": digest(path),
            "files": len(stamps),
            "latest_utc_s": max(stamps),
        }
    return report


def decode(folder, raw, ref):
    origin = raw["origin"]
    cycle = raw["cycle"]
    source = folder / (
        datetime.fromtimestamp(cycle, UTC).strftime("%Y%m%d%H") + "-point.json"
    )
    assert digest(source) == ref["point_digest"]
    points = read(source)["hourly"]
    hours = []
    for row in raw["points"]:
        h, r = divmod(row["t"] - cycle, 3600)
        assert r == 0
        stamp = int(
            datetime.fromisoformat(points["time"][h]).replace(tzinfo=UTC).timestamp()
        )
        assert stamp == row["t"] > origin
        for field, key in zip(
            FIELDS,
            ("temperature_2m", "dew_point_2m", "wind_speed_10m", "cloud_cover"),
            strict=True,
        ):
            assert row[field] == points[key][h] / (100 if field == "cloud_cover" else 1)
        hours.append(h)
    assert hours == list(range(9, 343, 3))
    stamps = released(folder, cycle, hours, origin)
    final = max(v["latest_utc_s"] for v in stamps.values())
    assert final == int(datetime.fromisoformat(ref["last_noaa_receipt"]).timestamp())
    return {
        "listing": stamps,
        "margin_s": origin - final,
        "point": digest(source),
        "hourly_count": len(points["time"]),
    }


def verify(day, db, metadata, previous):
    old, raw, ref, folder = archive(day)
    stamp = decode(folder, raw, ref)
    case, packet, _, _ = cross.prepare(
        day, Path(os.environ["W"]), Path(os.environ["X"])
    )
    _, water, _, base, _, _, _, clock = case
    complete, reach = partial(base, raw, "all")
    assert packet["weather"] == complete["weather"] and water == old["water"]
    issue = raw["origin"]
    lead = np.array([q["t"] - issue for q in raw["points"]])
    assert reach == lead[-1] and np.all(np.diff(lead) == 10800)
    available = clock[(clock > issue) & (clock % 900 == 0)]
    water_end = available[-1] - issue
    stop = min(reach, water_end)
    assert stop == old["supported_h"] * 3600
    use = available[available <= issue + stop]
    assert len(use) * 900 == stop
    paired = {}
    for s, row in previous["issues"][day]["stations"].items():
        if "bands" not in row:
            continue
        group = "earlier" if metadata[s]["original"] else "additional"
        checks, pair = matched(db, s, issue, use)
        assert checks["n"] == row["bands"]["all"]["n"]
        at = use[pair[0]] - issue
        section = paired.setdefault(group, {"stations": 0, "daily": [0] * 14})
        section["stations"] += 1
        for k in range(14):
            section["daily"][k] += int(
                np.sum((at > k * 86400) & (at <= (k + 1) * 86400))
            )
    return {
        **stamp,
        "issue": issue,
        "cycle": raw["cycle"],
        "driver": old["driver_sha256"],
        "water": water,
        "first_s": int(lead[0]),
        "last_s": int(reach),
        "weather_stamps": len(lead),
        "water_s": int(water_end),
        "common_s": int(stop),
        "common_quarters": len(use),
        "direct_stamps": int(np.sum(lead <= stop)),
        "before_first": int(np.sum(use < issue + lead[0])),
        "repeated_after_last": int(np.sum(available > issue + reach)),
        "unsupported_final_day": int((336 * 3600 - stop) // 900),
        "pairs": paired,
    }


def run():
    src = Path(os.environ["REF"])
    assert digest(src) == ARCHIVE
    metadata = read(PREVIOUS / "pondchannels.json")["details"]
    previous = read(PREVIOUS / "thermdecay.json")
    with closing(connect(src)) as db:
        out = {
            "archive": ARCHIVE,
            "issues": {d: verify(d, db, metadata, previous) for d in KEYS},
        }
    for d, r in out["issues"].items():
        print(
            d,
            r["margin_s"],
            r["last_s"] // 3600,
            r["water_s"] // 3600,
            r["common_quarters"],
            [v["daily"][-1] for v in r["pairs"].values()],
        )
    (Path(os.environ["U"]) / "skyspan.json").write_text(
        json.dumps(out, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    run()
