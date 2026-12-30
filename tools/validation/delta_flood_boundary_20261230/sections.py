"""Pair discharge, channel geometry and observed station level by visit ID."""

import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from acquire import PREVIOUS
from acquire import D as STUDY
from fetch import digest
from score import hydro, save
from visits import endpoints

FT = 0.3048
N = 0.04
S = 0.00011
B = 2000.0


def rectangle(q):
    depth = (q * N / (B * S**0.5)) ** 0.6
    return [B, B * depth, q / (B * depth)]


def records(cache, year, kind):
    p = cache / (kind + str(year) + ".json")
    a = json.loads(p.read_bytes())
    assert not any(r.get("rel") == "next" for r in a["links"])
    rows = [f["properties"] for f in a["features"]]
    for r in rows:
        assert r["monitoring_location_id"] == "USGS-11453000"
        t = datetime.fromisoformat(r["time"])
        assert t.year == year and t.month <= 5 and t.tzinfo
    return rows


def assemble(source, cache, out):
    days = set(json.loads((STUDY / "transfer.json").read_bytes())["65"])
    qa = json.loads((PREVIOUS / "support.json").read_bytes())["100-0"]["support"]
    days.update(k for k, r in qa.items() if r["clear"] and r["indices_m3s"])
    result = {}
    for year in (1998, 2006, 2011):
        direct = records(cache, year, "channels")
        pairs = records(cache, year, "visits")
        index = hydro(source if year == 2011 else source / str(year), year)[0]
        assert len({r["field_visit_id"] for r in direct}) == len(direct)
        for obs in direct:
            sub = [x for x in pairs if x["field_visit_id"] == obs["field_visit_id"]]
            assert len(sub) == 2 and all(
                x["approval_status"] == "Approved" and x["time"] == obs["time"]
                for x in sub
            )
            visit = {r["parameter_code"]: r for r in sub}
            q = visit["00060"]
            h = visit["00065"]
            assert q["unit_of_measure"] == "ft^3/s" and h["unit_of_measure"] == "ft"
            assert [
                obs["channel_" + k + "_unit"]
                for k in ["flow", "width", "area", "velocity"]
            ] == ["ft^3/s", "ft", "ft^2", "ft/s"]
            stamp = datetime.fromisoformat(obs["time"]).astimezone(
                ZoneInfo("America/Los_Angeles")
            )
            d = stamp.date()
            flow = float(obs["channel_flow"]) * FT**3
            width = float(obs["channel_width"]) * FT
            area = float(obs["channel_area"]) * FT**2
            velocity = float(obs["channel_velocity"]) * FT
            assert min(flow, width, area, velocity) > 0
            result[obs["measurement_number"]] = {
                "local": stamp.isoformat(),
                "visit": obs["field_visit_id"],
                "flow": flow,
                "width": width,
                "area": area,
                "velocity": velocity,
                "mean_depth": area / width,
                "channel_discrepancy": flow - float(q["value"]) * FT**3,
                "area_velocity_discrepancy_pct": (area * velocity / flow - 1) * 100,
                "level": float(h["value"]) * FT,
                "level_reference": h["vertical_datum"],
                "equipment": obs["measurement_type"],
                "technique": obs["channel_measurement_type"],
                "distance": obs["channel_location_distance"],
                "distance_unit": obs["channel_location_distance_unit"],
                "direction": obs["channel_location_direction"],
                "control": q["control_condition"],
                "rating": q["measurement_rated"],
                "qualifier": q["qualifier"],
                "stage_rating": h["measurement_rated"],
                "station_day": index.get(d, {}).get(0),
                "paired_photo": str(d) in days,
                "wide_model": rectangle(flow),
            }
    return dict(sorted(result.items()))


def survey(source, cache, out):
    rows = assemble(source, cache, out)
    urls = endpoints()
    receipts = {
        k: {"url": url, "sha256": digest(cache / (k + ".json"))}
        for k, url in urls.items()
    }
    save(out, "sections.json", {"receipts": receipts, "records": rows})


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    survey(*map(Path, sys.argv[1:]))
