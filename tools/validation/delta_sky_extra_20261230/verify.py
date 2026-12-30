"""Offline replay and cross-check from two public listings, without station access."""

from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET
import subprocess
import sys
import json

from extract import HERE, START, sha, save


def check_files(folder):
    result = {}
    for key, prefix, suffix in [
        ("0p25", "pgrb2.0p25.f", ""),
        ("surface", "sfluxgrbf", ".grib2"),
    ]:
        listing = folder / f"2026091800-{key}.xml"
        data = ET.parse(listing)
        entries = {r.findtext("{*}Key"): r for r in data.findall("{*}Contents")}
        times = []
        for h in range(9, 343, 3):
            for ext in ["", ".idx"]:
                path = f"gfs.20260918/00/atmos/gfs.t00z.{prefix}{h:03}{suffix}{ext}"
                entry = entries[path]
                modified = datetime.fromisoformat(entry.findtext("{*}LastModified"))
                assert int(entry.findtext("{*}Size")) > 0 and modified < START
                times.append(modified)
        result[key] = dict(
            receipts=len(times),
            last_utc=max(times).isoformat(),
            margin_seconds=(START - max(times)).total_seconds(),
            source=sha(listing),
        )
    return result


def main(folder):
    subprocess.run(
        [sys.executable, str(HERE / "extract.py"), str(folder)], check=True, timeout=90
    )
    point = folder / "2026091800-point.json"
    data = json.loads(point.read_bytes())
    raw = data["hourly"]
    driver = json.loads((folder / "driver.json").read_bytes())["09-18"]
    for row, h in zip(driver["points"], range(9, 343, 3), strict=True):
        valid = datetime.fromisoformat(raw["time"][h]).replace(tzinfo=timezone.utc)
        assert row == dict(
            t=int(valid.timestamp()),
            air_temperature=raw["temperature_2m"][h],
            dew_point=raw["dew_point_2m"][h],
            wind_speed=raw["wind_speed_10m"][h],
            cloud_cover=raw["cloud_cover"][h] / 100,
        )
    checks = []
    for item in json.loads((HERE / "components.json").read_bytes()):
        units = {k: x["unit"] for k, x in item["measurements"].items()}
        assert units == dict(
            UGRD="[m/s]", VGRD="[m/s]", PRES="[Pa]", SPFH="[kg/kg]", TCDC="[%]"
        )
        m = item["comparison"]
        checks.append(
            dict(
                hour=item["h"],
                dew_point_delta_c=m["dew_point_c"] - m["dew_native_c"],
                wind_delta_ms=m["wind_point_ms"] - m["wind_native_ms"],
            )
        )
    assert len(checks) == 2 and all(
        r["passes"] for r in json.loads((HERE / "cloud.json").read_bytes())
    )
    out = dict(
        sources=check_files(folder),
        points=len(driver["points"]),
        components=checks,
        extraction=sha(HERE / "extract.py"),
        verifier=sha(HERE / "verify.py"),
        weather=sha(folder / "driver.json"),
        reproduced={
            p: sha(HERE / (p + ".json"))
            for p in [
                "availability",
                "points",
                "native",
                "components",
                "cloud",
                "driver",
            ]
        },
    )
    save(HERE / "verified.json", (json.dumps(out, indent=2) + "\n").encode())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Python assertions required")
    main(Path(sys.argv[1]).resolve())
