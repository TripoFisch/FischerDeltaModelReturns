"""Check both direction conventions without selecting by conductivity fit."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from excursion import DT, FT, ROOT, WINDOWS, approved, load_window, study, timestamp
from retrieve import data_digest, figure_url, stage_url

GAUGES = {"11313405": "obi", "11313315": "byron", "11312676": "mdm"}
LAT = (37.9699230604676, 37.8910362744032)
BETA = (37.94021 - LAT[1]) / (LAT[0] - LAT[1])


def independent(folder, label, expected, query):
    data = (folder / (label + ".rdb")).read_bytes()
    if query != expected["url"] or data_digest(data) != expected["data_sha256"]:
        raise ValueError("Unexpected campaign source")
    header = None
    for line in data.decode("utf-8").splitlines():
        fields = line.split("\t")
        if fields[0] == "agency_cd":
            header = fields
        if fields[0] == "USGS":
            yield dict(zip(header, fields, strict=True))


def levels(folder, day, receipts):
    tag = "stage-" + day
    maps = {k: {} for k in GAUGES.values()}
    if tag in receipts:
        for r in independent(folder, tag, receipts[tag], stage_url(day)):
            t = timestamp(r["datetime"], r["tz_cd"])
            col = [k for k in r if k.endswith("_00065")]
            if len(col) != 1:
                raise ValueError("Choose the stage parameter from the catalog")
            series = maps[GAUGES[r["site_no"]]]
            if t in series:
                raise ValueError("Duplicate stage")
            series[t] = FT * approved(r[col[0]], r[col[0] + "_cd"])
    first = timestamp(day + " 00:00", "PST")
    return {
        k: np.array([m.get(first + i * DT, np.nan) for i in range(14 * 96)])
        for k, m in maps.items()
    }


def figure(folder, receipts):
    if "figure" not in receipts:
        return []
    v = {}
    for r in independent(folder, "figure", receipts["figure"], figure_url()):
        t = timestamp(r["datetime"], r["tz_cd"])
        v[t] = approved(r["312805_72255"], r["312805_72255_cd"])
    out = []
    for hours in (48, 72):
        first = timestamp("2021-10-16 00:00", "PST")
        sampled = np.array([v.get(first + i * DT, np.nan) for i in range(4 * hours)])
        valid = sampled[np.isfinite(sampled)]
        if valid.size:
            out.append(
                {
                    "hours": hours,
                    "approved": len(valid),
                    "native_min_ft_s": float(np.min(valid)),
                    "native_max_ft_s": float(np.max(valid)),
                }
            )
    return out


def tendency(u, radius):
    """Local acceleration plus drag. No optimized time or phase shift."""
    ds = (u[2:] - u[:-2]) / (2 * DT)
    if radius:
        ds = ds + 9.80665 * 0.0432**2 / radius ** (4 / 3) * u[1:-1] * abs(u[1:-1])
    return ds


def stage_comparison(day, data, h):
    records = []
    locations = {
        "both": BETA * h["obi"] + (1 - BETA) * h["byron"],
        "obi": h["obi"],
        "byron": h["byron"],
    }
    for location, west in locations.items():
        head = (west - h["mdm"])[1:-1]
        for radius in (0, 2, 4, 6):
            for lane in ("un", "us"):
                force = tendency(data[lane], radius)
                ok = np.isfinite(force) & np.isfinite(head)
                rho = None
                if ok.sum() > 1 and head[ok].std() > 0 and force[ok].std() > 0:
                    # Pearson correlation subtracts both means over matched readings.
                    rho = round(float(np.corrcoef(head[ok], force[ok])[0, 1]), 6)
                records.append(
                    {
                        "period": day,
                        "source": location,
                        "lane": lane,
                        "radius_m": radius,
                        "pairs": int(ok.sum()),
                        "fraction": round(float(ok.mean()), 6),
                        "rho": rho,
                    }
                )
    return records


def favored(rows):
    main = [r for r in rows if r["source"] == "both" and r["radius_m"] in (2, 4, 6)]
    if len(main) != 24 or any(r["rho"] is None for r in main):
        return "incomplete"
    for sign, name in ((1, "positive east"), (-1, "negative east")):
        if all(
            sign * r["rho"] > 0
            and (r["radius_m"] != 4 or r["fraction"] >= 0.75 and abs(r["rho"]) > 0.3)
            for r in main
        ):
            return name
    return "unresolved"


def checks(folder, geom, output):
    receipts = json.loads((ROOT / "sources.json").read_bytes())
    all_rows = []
    for day in WINDOWS:
        if day not in receipts:
            continue
        data, _ = load_window(folder / (day + ".rdb"), day, receipts[day])
        all_rows.extend(stage_comparison(day, data, levels(folder, day, receipts)))
    result = {
        "west_weight_obi": BETA,
        "hydraulic_sign": favored(all_rows),
        "figure": figure(folder, receipts),
    }
    output.mkdir(exist_ok=False)
    with (output / "stage.csv").open("x", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=list(all_rows[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(all_rows)
    (output / "check.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )
    study(folder, geom, output / "positive", 1)
    study(folder, geom, output / "negative", -1)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("folder", "geom", "output"):
        p.add_argument(key, type=Path)
    checks(**vars(p.parse_args()))
