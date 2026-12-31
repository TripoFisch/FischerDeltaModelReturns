"""Offline siting audit using pre-registered inputs, independent terrain and issued fields."""

import argparse
import csv
import gc
import hashlib
import json
import tomllib
from pathlib import Path

from siting_bed import Bed, lane_levels, lane_summary, summarize
from siting_fields import HOURS, fields, first_day, node_audit
from siting_map import HERE, Network, compare, map_stations, require
from siting_volume import compare_volume, railroad


def read(path):
    return json.loads(path.read_bytes())


def table(path, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def verify(sources, roots):
    for label, sha in sources.items():
        root, rest = label.split("/", 1)
        target = roots[root] / rest
        require(
            target.resolve().is_relative_to(roots[root].resolve()),
            "Unexpected input path",
        )
        with target.open("rb") as stream:
            require(
                hashlib.file_digest(stream, "sha256").hexdigest() == sha,
                "Input changed " + label,
            )


def run(model, early, issued, wide, south, railroad_grid, output):
    manifest = read(HERE / "inputs.json")
    roots = {"study": HERE, "model": model, "early": early, "issued": issued}
    for name, path in [("wide", wide), ("south", south), ("railroad", railroad_grid)]:
        roots[name] = path.parent
        key = name + "/" + path.name
        require(key in manifest["inputs"], "Unexpected grid archive name")
    verify(manifest["inputs"], roots)
    previous = early / "versions/ours"
    region = model / "regions/sf-bay-delta"
    prior = model / "tools/validation/delta_gauge_element_20261231"
    fields_early = {
        "live": read(early / "geometry/delta.json"),
        "live:ours": read(previous / "geometry/delta.json"),
    }
    geo = read(issued / "geometry/delta.json")
    net = Network(geo, read(region / "display_water.json"))
    overlays = tomllib.loads((region / "overlays.toml").read_text(encoding="utf-8"))
    dsm = tomllib.loads((region / "dsm2.toml").read_text(encoding="utf-8"))
    rows, positions, audit = map_stations(net, prior, overlays, dsm, fields_early)
    stage = fields(issued, "", len(net.elem), ["level"])["level"]
    require(stage.shape[0] == len(HOURS), "Unexpected stage grid")
    bed = Bed(wide, "dem_delta_10m_20250312.tif", 10)
    survey = summarize(net, bed, positions, 10)
    sections = railroad(net, bed, "Delta 10 m")
    lanes = lane_levels(net, bed, [258, 229, 230, 213, 106], stage, 10)
    storage = compare_volume(net, bed, issued)
    del bed
    gc.collect()
    bed = Bed(south, south.stem + ".tif", 2)
    survey.extend(summarize(net, bed, positions, 2))
    lanes.extend(lane_levels(net, bed, [229, 230, 213], stage, 2))
    del bed
    gc.collect()
    bed = Bed(railroad_grid, railroad_grid.stem + ".tif", 2)
    sections.extend(railroad(net, bed, "Railroad 2 m"))
    lanes.extend(lane_levels(net, bed, [258], stage, 2))
    issue, contrasts = first_day(issued, net, geo, rows, survey)
    metadata = {
        "quartiles": compare(rows),
        "end_gaps_m_over_one": net.slips,
        "issue": issue,
        "separate_earlier_check": node_audit(previous),
    }
    output.mkdir(exist_ok=False)
    for key, items in [
        ("identity", audit),
        ("locations", rows),
        ("support", survey),
        ("storage", storage),
        ("railroad", sections),
        ("spatial", contrasts),
        ("dividers", lanes),
        ("alternatives", lane_summary(lanes)),
    ]:
        table(output / (key + ".csv"), items)
    (output / "summary.json").write_text(
        json.dumps(metadata, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ["model", "early", "issued", "wide", "south", "railroad_grid", "output"]:
        p.add_argument(key, type=Path)
    run(**vars(p.parse_args()))
