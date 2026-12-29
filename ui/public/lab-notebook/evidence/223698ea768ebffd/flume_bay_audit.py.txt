"""Read only the pre-existing USGS geometry records in the research project."""

import collections
import json
import tarfile
from datetime import UTC, datetime

import numpy as np
from fdmr_adapters import usgs
from fdmr_plugins.river_routing import fields
from fdmr_runner.region import load_region
from fdmr_store import ChannelMeasurement

from flume_guard import audit, records
from flume_sources import ROOT, digest, read, save

REGION = ROOT / "regions/sf-bay-delta/region.toml"
EVIDENCE = ROOT / "tools/validation"
SOURCE = EVIDENCE / "river_measurement_audit"
NOW = int(datetime(2026, 12, 29, tzinfo=UTC).timestamp())
SELECT = ("11390500", "11389500", "11425500")


def rows():
    filename = SOURCE / "source-evidence.tar.gz"
    assert digest(filename) == read("source-audit", SOURCE)["archive_sha256"]
    found = collections.defaultdict(list)
    with tarfile.open(filename) as tar:
        for item in tar:
            if not item.name.endswith(".json"):
                continue
            assert item.isfile() and item.size < 2000000
            obj = json.load(tar.extractfile(item))
            if not isinstance(obj, dict):
                continue
            for feature in obj.get("features", []):
                p = feature["properties"]
                if "channel_width" not in p:
                    continue
                site = p["monitoring_location_id"].removeprefix("USGS-")
                assert site in SELECT
                assert p["time"].startswith("2026-")
                t = usgs.iso_utc(p["time"])
                q = usgs._num(p, "channel_flow", usgs.FLOW)
                if q is None:
                    continue
                found[site].append(
                    ChannelMeasurement(
                        t,
                        q,
                        usgs._num(p, "channel_area", usgs.AREA),
                        usgs._num(p, "channel_width", usgs.LENGTH),
                        usgs._num(p, "channel_velocity", usgs.SPEED),
                    )
                )
    return found


def detail(ms, since=None):
    use = [
        m
        for m in ms
        if m.area and m.width and m.flow > 0 and (since is None or m.t >= since)
    ]

    def distinct(field):
        return len({getattr(m, field) for m in use})

    result = {
        "available": len(ms),
        "valid": len(use),
        "widths": distinct("width"),
        "areas": distinct("area"),
        "flows": distinct("flow"),
        "status": audit(ms, since=since),
    }
    return result


def main():
    source = rows()
    c = read("tributary_measurements", EVIDENCE / "river_budget/inputs")
    assert c["columns"] == ["t", "flow_m3s", "area_m2"]
    archive = {v["site"]: len(v["measurements"]) for v in c["stations"].values()}
    region = load_region(REGION)
    methods = {
        s["id"]: fields.channel_method(region, s["id"])
        for s in region.reaches
        if s["kind"] == "river-routing"
    }
    sites = []
    since = NOW - fields.MEASUREMENTS_YEARS * 365 * fields.DAY
    for gauge in region.gauges:
        method = methods[gauge.reach]
        site = gauge.place_site
        row = {
            "reach": gauge.reach,
            "name": gauge.name,
            "location": gauge.site,
            "source": gauge.source,
            "shape_site": site,
            "method": method,
            "uses_older_if_recent_missing": bool(site and site != gauge.site),
        }
        if method != fields.POWER_LAW:
            row["status"] = "other method"
        elif not site:
            row["status"] = "no direct fit"
        elif site not in source:
            row["status"] = "no archived full section"
        else:
            data = detail(source[site], since=since)
            row["current_rule"] = data
            row["whole_archive"] = detail(source[site])
            row["status"] = data["status"]["stock"]
        if site in archive:
            row["pairs_without_width"] = archive[site]
        sites.append(row)
    # A controlled construction only. Width and discharge units and the
    # true field-visit geometry must never be inferred from these rows.
    flow = np.geomspace(0.001, 3.0, 80)
    area = flow**0.5 * np.maximum(flow / flow[39], 1.0) ** 0.42
    control = detail(records(flow, area, np.ones_like(area)))
    counts = collections.Counter(m["status"] for m in sites)
    result = {
        "cutoff_utc_s": NOW,
        "recent_since_s": since,
        "routes": methods,
        "counts": counts,
        "gauges": sites,
        "previously_audited_archive": {k: detail(v) for k, v in source.items()},
        "other_pairs_lack_width": archive,
        "synthetic_only": control,
    }
    print("routes", len(methods), "gauges", len(sites), counts)
    print(result["previously_audited_archive"])
    save("bay-audit", result)


if __name__ == "__main__":
    main()
