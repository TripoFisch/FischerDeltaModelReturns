"""Run a conditional two-lane experiment against a fixed publication. No gauge outcomes."""

import argparse
import csv
import gc
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from lane_forcing import CLOCK, TRACERS, force, forecast, run
from lane_profiles import ROOT, SITING, curves, geometry, observer, survey

CASES = (
    ("sealed", 0.0),
    ("redistribute", 0.0),
    ("exchange", 0.0),
    ("exchange", -0.25),
    ("exchange", 0.25),
)


def read(p):
    return json.loads(p.read_bytes())


def write(p, rows):
    with p.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def verify(model, issued, south, railroad):
    """The source identities of the stage, terrain and map are part of the gate."""
    manifest = read(ROOT / "inputs.json")
    roots = {
        "siting": SITING,
        "local": ROOT,
        "model": model,
        "issued": issued,
        "south": south.parent,
        "railroad": railroad.parent,
    }
    for label, p in [("south", south), ("railroad", railroad)]:
        if label + "/" + p.name not in manifest["files"]:
            raise ValueError("Unverified terrain")
    for key, expected in manifest["files"].items():
        label, rel = key.split("/", 1)
        path = roots[label] / rel
        if not path.resolve().is_relative_to(roots[label].resolve()):
            raise ValueError("Unexpected input path")
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError("Unverified input " + key)
    driver = model / "python/fdmr_plugins/dsm2/driver.py"
    if (
        'DATUM = "NAVD88"' not in driver.read_text(encoding="utf-8")
        or manifest["stage_datum"] != "NAVD88 m"
    ):
        raise ValueError("Unverified vertical datum")
    return manifest["stage_datum"]


def cases(net, table, j, side, data):
    """Compare all registered algorithms at common time steps and verify convergence."""
    runs = []
    traces = {}
    for dt in (60, 30, 300):
        f = force(net, j, data, dt)
        for rule, shift in CASES:
            row, trace = run(f, table, rule, shift, side)
            traces[rule, shift, dt] = trace
            runs.append({"channel": j, **row})
    agreement = []
    for rule, shift in CASES:
        row = {"channel": j, "rule": rule, "stage_shift_m": shift}
        for dt in (60, 300):
            gap = np.abs(traces[rule, shift, dt] - traces[rule, shift, 30])
            for i, key in enumerate(TRACERS):
                row[key + "_" + str(dt) + "_vs_30"] = float(f"{gap[:, i, :].max():.8g}")
        row["step_flag"] = int(
            row["ec_60_vs_30"] > 0.1 or row["salinity_60_vs_30"] > 0.0001
        )
        agreement.append(row)
    return runs, agreement, traces


def items(model, issued, south, railroad, datum):
    # Adjacent registered scripts, verified before importing.
    if str(SITING) not in sys.path:
        sys.path.insert(0, str(SITING))
    from siting_bed import Bed
    from siting_map import Network, read_csv

    net = Network(
        read(issued / "geometry/delta.json"),
        read(model / "regions/sf-bay-delta/display_water.json"),
    )
    previous = read_csv(SITING / "dividers.csv")
    public = read_csv(SITING / "public.csv")
    tables = {}
    ratings = []
    summary = {}
    for grid, ids in [(railroad, (258,)), (south, (229, 230, 213)), (None, (106,))]:
        bed = Bed(grid, grid.stem + ".tif", 2) if grid else None
        for j in ids:
            proof, strips = survey(net, bed, j, datum, previous)
            placement = observer(net, bed, j, strips, proof, public)
            record = {
                "disabled": proof.reason(),
                "available": len(strips),
                "sections": proof.sections,
                "supported_stations_m": list(proof.stations),
                "observation": placement,
            }
            if not proof.reason():
                line = net.lines[j]
                length = net.elem[j]["end_m"] - net.elem[j]["start_m"]
                table = geometry(strips, line.length, length)
                tables[j] = table
                record["unsupported_from_start_m"] = round(proof.stations[0], 2)
                record["unsupported_from_end_m"] = round(
                    line.length - proof.stations[-1], 2
                )
                levels = np.arange(5, 26) * 0.1
                a, k, opening = curves(table, levels)
                for h, area, flow, width in zip(levels, a, k, opening, strict=True):
                    ratings.append(
                        {
                            "channel": j,
                            "stage_m": round(float(h), 2),
                            "left_volume_share": round(float(area), 6),
                            "left_flow_share": round(float(flow), 6),
                            "vertical_opening_m2": round(float(width), 4),
                        }
                    )
            summary[j] = record
        del bed
        gc.collect()
    return net, tables, ratings, summary


def experiment(model, issued, south, railroad, output):
    from lane_handoff import handoff, supply_checks

    datum = verify(model, issued, south, railroad)
    net, tables, ratings, summary = items(model, issued, south, railroad, datum)
    data = forecast(issued, len(net.elem))
    runs = []
    steps = []
    donors = []
    junction = []
    for j, table in tables.items():
        r, c, traces = cases(net, table, j, summary[j]["observation"]["side"], data)
        runs.extend(r)
        steps.extend(c)
        d, scaled, checks = supply_checks(j, net, table, data, traces)
        donors.extend(d)
        summary[j]["controls"] = checks
        if j == 258:
            junction = handoff(net, table, data, traces, scaled)
    s = {
        "cycle": read(issued / "index.json")["cycle"],
        "published": read(issued / "source.json")["published"],
        "start": int(CLOCK[0]),
        "end": int(CLOCK[-1]),
        "quarter_hours": len(CLOCK),
        "support": summary,
        "flagged": sum(r["step_flag"] for r in steps),
        "max_budget_error": max(
            r[k] for r in runs for k in ("volume_error", "load_error", "face_error")
        ),
    }
    output.mkdir(exist_ok=False)
    (output / "result.json").write_text(
        json.dumps(s, sort_keys=True, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    for filename, rows in [
        ("runs", runs),
        ("steps", steps),
        ("profiles", ratings),
        ("donors", donors),
        ("junction", junction),
    ]:
        if rows:
            write(output / (filename + ".csv"), rows)
    print(
        "Enabled",
        sorted(tables),
        "step flags",
        s["flagged"],
        "max residual",
        s["max_budget_error"],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("model", "issued", "south", "railroad", "output"):
        parser.add_argument(arg, type=Path)
    experiment(**vars(parser.parse_args()))
