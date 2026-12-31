"""Reproduce the station mapping using only declared model and sensor metadata."""
from pathlib import Path
import json
import sys
import tomllib

from fdmr_plugins import open_network

MODELS = ('rhine-meuse','puget-sound','columbia','ny-harbor')


def mapped(folder):
    cfg, geometry = open_network.load(folder, "tidal")
    sources = tomllib.loads((folder / "region.toml").read_text(encoding="utf-8"))["stations"]
    stages = {j["stage"]["site"] for j in cfg["junctions"] if "stage" in j}
    missing, rows = [], []
    for point in cfg["stations"]:
        if not point.get("level", True):
            continue
        site = point["site"]
        reported = [r for r in sources if r["site"] == site and "water_level" in r["quantities"]]
        if not reported:
            missing.append(site)
            continue
        provider, = reported
        source = provider["source"]
        datum = cfg["network"]["datum"]
        assert datum == geometry["datum"]
        assert (source, datum, provider.get("datum")) in {
            ("rws","NAP",None), ("noaa-tides","NAVD88","NAVD")}
        idx, section = open_network.place(geometry["channels"], point)
        channel = geometry["channels"][idx]["id"]
        role = "boundary" if site in stages else "independent" if point.get("held_out") else "regional"
        assert not (site in stages and point.get("held_out"))
        info = dict(site=site, name=provider["name"], channel=channel, section=section,
                    source=source, datum=datum, measure="level", role=role)
        if provider.get("datum"):
            info.update(qualifier=provider["datum"])
        # Marollegat has two legacy coordinates at the same cross section.
        # Count one instrument once. A different section must be investigated.
        other = [r for r in rows if r["site"] == site]
        if other:
            assert other == [info], (site, "conflicting gauge sections")
        else:
            rows.append(info)
    return rows, missing


def config(rows):
    def fmt(row):
        return "\n".join(f"{k} = {json.dumps(v, ensure_ascii=False)}" for k,v in row.items())
    return ("# Water level at the pre-existing model section nearest each gauge.\n"
            "# The archive begins with the first delivered station-level file.\n" +
            "".join("\n[[gauges]]\n" + fmt(row) + "\n" for row in rows))


if __name__ == "__main__":
    for model in MODELS:
        region = Path("regions") / model
        rows, missing = mapped(region)
        expected = config(rows)
        target = region/"tidal_scores.toml"
        if sys.argv[1:] == ["--write"]:
            with target.open("x", encoding="utf-8") as stream:
                stream.write(expected)
        assert target.read_text(encoding="utf-8") == expected
        print(model, len(rows), "no water-level feed", missing)
