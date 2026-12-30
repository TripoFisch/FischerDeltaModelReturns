"""Check the last valid bracket using archived manifest pages only."""

import json
import os
from datetime import UTC, datetime
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
from metwindow import Instant, instant, list_state, plan
from run_weather import KEYS, archive, digest, read


def described(path, run):
    lines = path.read_text().splitlines()
    fields = {}
    for name, level in [
        ("TMP", "2 m above ground"),
        ("UGRD", "10 m above ground"),
        ("VGRD", "10 m above ground"),
        ("TCDC", "entire atmosphere"),
    ]:
        marker = f":d={run:%Y%m%d%H}:{name}:{level}:"
        (row,) = [s for s in lines if marker in s]
        fields[name] = row.split(marker)[1].split(":")[0]
    return {"sha256": digest(path), "fields": fields}


def availability(folder, run, goal, cutoff):
    index = {}
    for k, prefix, extension in [
        ("0p25", "pgrb2.0p25.f", ""),
        ("surface", "sfluxgrbf", ".grib2"),
    ]:
        root = f"gfs.{run:%Y%m%d/%H}/atmos/gfs.t{run:%H}z.{prefix}"
        filename = folder / f"{run:%Y%m%d%H}-{k}.xml"
        page = ET.parse(filename)
        entries = page.findall("{*}Contents")
        required = {f"{root}{goal:03}{extension}{ext}" for ext in ("", ".idx")}
        partial = page.findtext("{*}IsTruncated") == "true"
        found = {}
        for item in entries:
            key = item.findtext("{*}Key")
            if key in required and int(item.findtext("{*}Size")) > 0:
                found[key] = int(
                    datetime.fromisoformat(item.findtext("{*}LastModified")).timestamp()
                )
        index[k] = {
            "count": len(entries),
            "truncated": partial,
            "next_page_present": bool(page.findtext("{*}NextContinuationToken")),
            "last_item": entries[-1].findtext("{*}Key").split(root)[-1],
            "keys_in_bundle": len(found),
            "state": list_state(required, found, cutoff, partial),
            "sha256": digest(filename),
        }
    return index


def inspect(day, prior):
    old, sky, _ref, folder = archive(day)
    run = datetime.fromtimestamp(old["cycle"], UTC)
    issue = old["issue"]
    goal = plan(old["cycle"], issue)
    idx = folder / f"{run:%Y%m%d%H}-342.surface.idx"
    payload = described(idx, run)
    inventory = availability(folder, run, goal["last_hour"], issue)
    released = issue - prior["margin_s"]
    trials = {}
    for field in ("air_temperature", "wind_speed"):
        pts = [Instant(r["t"], released, r[field]) for r in sky["points"]]
        targets = np.arange(pts[0].valid, pts[-1].valid + 1, 900)
        x = [p.valid for p in pts]
        verified = np.array([instant(pts, issue, t) for t in targets])
        existing = np.interp(targets, x, [p.value for p in pts])
        assert np.allclose(verified, existing, rtol=0.0, atol=1.0e-10)
        trials[field] = {
            "quarter_checks": len(targets),
            "agreement": float(np.max(abs(verified - existing))),
            "can_sample_end": bool(instant(pts, issue, issue + 336 * 3600) is not None),
        }
    return {
        "plan": goal,
        "surface_index": payload,
        "prefixes": inventory,
        "sample_test": trials,
        "point_hours": prior["hourly_count"],
        "issue": issue,
        "cycle": old["cycle"],
        "water_h": int(prior["water_s"] // 3600),
        "fully_paired": bool(
            prior["water_s"] >= 336 * 3600
            and all(q["can_sample_end"] for q in trials.values())
        ),
    }


if __name__ == "__main__":
    checked = read(Path(__file__).resolve().parent / "skyspan.json")["issues"]
    result = {k: inspect(k, checked[k]) for k in KEYS}
    (Path(os.environ["U"]) / "bundletail.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
