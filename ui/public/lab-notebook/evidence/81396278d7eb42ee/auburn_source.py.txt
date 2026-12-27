"""Check for an actual thermometer at the requested Green River site before modelling."""
from pathlib import Path
import sys
import tomllib
import argparse
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"columbia_thermal_20261227"))
from intake_columbia import checked, read, save

SITE = "12113000"
REGION = HERE.parents[2]/"regions/puget-sound"


def inventory(folder, forecasts):
    refs = checked(folder, "fetch.jsonl")
    site = read(folder/(SITE+".json"))
    assert site["properties"]["id"] == "USGS-"+SITE
    region = tomllib.loads((REGION/"region.toml").read_text("utf8"))
    cfg, = [s for s in region["stations"] if s["site"] == SITE]
    assert cfg["source"] == "usgs" and "water_temperature" in cfg["quantities"]
    reach = read(REGION/"green.json")
    assert reach["gauges_m"][SITE] == 46980.
    result = {}
    for key in ("series.json", "all.json", "nearby.json"):
        x = read(folder/key)
        assert len(x["features"]) == x["numberReturned"]
        assert not any(r["rel"] == "next" for r in x["links"])
        query = parse_qs(urlsplit(refs[key]["url"]).query)
        if key != "nearby.json":
            assert query["monitoring_location_id"] == ["USGS-"+SITE]
        if key != "all.json":
            assert query["parameter_code"] == ["00010"]
        rows = [row["properties"] for row in x["features"]]
        result[key] = [{k: r[k] for k in ("id", "monitoring_location_id", "parameter_code",
                                         "parameter_name", "unit_of_measure", "statistic_id")} for r in rows]
    assert not result["series.json"] and not result["nearby.json"] and result["all.json"]
    assert all(v["monitoring_location_id"] == "USGS-"+SITE and v["parameter_code"] != "00010"
               for v in result["all.json"])
    files = [k for k in refs if k.endswith(".csv")]
    assert len(files) == 3
    for k in files:
        args = parse_qs(urlsplit(refs[k]["url"]).query)
        assert args["parameter_code"] == ["00010"] and args["monitoring_location_id"] == ["USGS-"+SITE]
        assert (folder/k).stat().st_size == 0
    key = "AUBW1-fc.json"
    ref = checked(forecasts, "fetch.jsonl")[key]
    assert ref["url"].endswith("/AUBW1/stageflow/forecast")
    fc = read(forecasts/key)
    assert fc["primaryName"] == "River Discharge" and fc["secondaryName"] == "Stage"
    issued = read(HERE.parent/"field_outlook_20261227/inventory.json")["regions"]["puget-sound"]
    assert not issued["reaches"]["green"]["quality"]
    return dict(site=SITE, name=site["properties"]["monitoring_location_name"],
                xy=site["geometry"]["coordinates"], requested=cfg["quantities"],
                chainage=reach["gauges_m"][SITE], publication=issued["issue"], fields=[],
                available=result, nwps={k: v for k, v in fc.items() if k != "data"},
                receipts=refs | {key: ref}, supported=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("forecasts", type=Path)
    result = inventory(**vars(p.parse_args()))
    save(HERE/"sources.json", result)
    print(result["name"], result["requested"], result["publication"], result["supported"])
