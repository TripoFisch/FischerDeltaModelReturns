"""Can nearby acoustic profiles justify slower near-bed displacement?"""

import hashlib
import itertools
import json
import sys
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import bearing
import gradient
import numpy as np

BASE = Path(__file__).resolve().parents[1] / "bay_bed_density_20261229"
MONTHS = ("2021-08", "2022-01", "2022-08")
SITES = ("CM24", "CM31", "TOL")


def fits(times, flow, sign):
    """Direct sign change with two unbroken samples on each side."""
    a = sign * flow
    crossings = []
    for i in range(2, len(a) - 1):
        band = a[i - 2 : i + 2]
        if not np.isfinite(band).all() or min(band[2:]) < 0 or max(band[:2]) >= 0:
            continue
        if min(band[:2]) > -0.02 or max(band[2:]) < 0.02:
            continue
        crossings.append(times[i - 1] - a[i - 1] * 15 / (a[i] - a[i - 1]))
    return np.array(crossings)


def reversal(pair, sign):
    t = np.arange(len(pair)) * 15.0
    lo, hi = (fits(t, x, sign) for x in pair.T)
    differences = []
    for a in lo:
        j = hi[np.abs(hi - a) <= 90]
        if len(j) == 1 and (abs(lo - j[0]) <= 90).sum() == 1:
            differences.append(j[0] - a)
    return {
        "lower": len(lo),
        "upper": len(hi),
        "matched": len(differences),
        "lower_first_median_minutes": np.median(differences) if differences else None,
    }


def displacements(pair, sign):
    """Complete same-sign excursions of the measured layer mean only."""
    u = pair.mean(axis=1) * sign
    cuts = np.flatnonzero(np.diff((u > 0).astype(int))) + 1
    result = []
    for start, end in itertools.pairwise(cuts):
        if u[start] > 0 and np.isfinite(u[[start - 1, end]]).all():
            result.append((pair[start:end] * sign * 900.0).sum(axis=0))
    if not result:
        return {"complete": 0}
    x = np.array(result)
    return {
        "complete": len(x),
        "median_lower_m": np.median(x[:, 0]),
        "median_upper_m": np.median(x[:, 1]),
        "median_mean_m": np.median(x.mean(axis=1)),
    }


def measures(pair, mask, sign, cutoff):
    u = pair.mean(axis=1)
    eligible = mask & np.isfinite(u) & (sign * u > cutoff)
    if not eligible.any():
        return {"n": 0}
    a = sign * pair[eligible]
    lower, upper = a.sum(axis=0) * 900
    return {
        "n": len(a),
        "lower_m": lower,
        "upper_m": upper,
        "lower_over_mean": lower / ((lower + upper) / 2),
        "lower_moving_against": int(sum(a[:, 0] < -0.02)),
        "upper_moving_against": int(sum(a[:, 1] < -0.02)),
    }


def vertical_contrast(sensors, site, conductance):
    """The second CM31 sensor has no recorded height. Keep these currents only."""
    labels = [
        r["sublocation_identifier"] or "" for r in sensors[site]["labels"].values()
    ]
    supported = sorted(v.split("-")[0] for v in labels) == ["LOWER", "UPPER"]
    return conductance if supported else np.full_like(conductance, np.nan), supported


def describe(pair, specific):
    good = np.isfinite(pair).all(axis=1)
    valid = np.isfinite(specific).all(axis=1)
    saltier = valid & (specific[:, 0] * 0.95 > specific[:, 1] * 1.05)
    ids = np.arange(len(pair))
    masks = {
        "full": good,
        "first": ids < 1344,
        "second": ids >= 1344,
        "saline": saltier,
        "other": valid & ~saltier,
    }
    section = {}
    for k, m in masks.items():
        x = good & m
        section[k] = {
            "pairs": int(x.sum()),
            "opposed": int(
                sum(
                    x & (np.min(pair, axis=1) <= -0.02) & (np.max(pair, axis=1) >= 0.02)
                )
            ),
            "directions": {
                name: {str(cut): measures(pair, m, sign, cut) for cut in (0.0, 0.02)}
                for name, sign in (("flood", -1), ("ebb", 1))
            },
        }
    eligible = min(section[k]["pairs"] for k in ("first", "second")) >= 1076
    if not eligible:
        return {
            "eligible": False,
            "coverage": {k: v["pairs"] for k, v in section.items()},
        }
    tested = [
        section[k]["directions"]["flood"][str(cut)]["lower_over_mean"]
        for k in ("first", "second", "full")
        for cut in (0.0, 0.02)
    ]
    return {
        "eligible": True,
        "segments": section,
        "all_slower": bool(max(tested) < 1.0),
        "below_half": bool(max(tested) <= 0.5),
        "turns": {k: reversal(pair, sign) for k, sign in (("flood", -1), ("ebb", 1))},
        "excursions": {
            k: displacements(pair, sign) for k, sign in (("flood", -1), ("ebb", 1))
        },
    }


def read(name):
    return json.loads((BASE / (name + ".json")).read_bytes())


def run(archive, raw):
    with archive.open("rb") as f:
        sha = hashlib.file_digest(f, "sha256").hexdigest()
    if sha != read("inputs")["adcp"]["sha256_local"] or set(bearing.MO) != set(MONTHS):
        raise ValueError("Changed record or period")
    ref = read("bearing")
    output = {"velocity_sha256": sha, "sites": {}}
    with ZipFile(archive) as files, patch.object(gradient, "RAW", raw):
        for site in SITES:
            meta = bearing.process(files, site)
            cases = output["sites"][site] = {}
            for month in MONTHS:
                record = meta[month]
                if "n" not in record:
                    cases[month] = {"eligible": False, "wet": record["wet"]}
                    continue
                if (
                    record["n"] != ref[site][month]["n"]
                    or not record["full"]["pass_axis"]
                ):
                    raise ValueError("Earlier coverage or orientation changed")
                # The previous archive exports velocities positive inland.
                # Use positive seaward here, leaving lower in column zero.
                pair = -np.load(bearing.ST / (site + month + ".npy"))
                conductance, flags = gradient.unpack(
                    month, site, read("sensors"), read("water")
                )
                if pair.shape != (2688, 2):
                    raise ValueError("Unknown profile support")
                aligned, supported = vertical_contrast(
                    read("sensors"), site, conductance[192:]
                )
                series = describe(pair, aligned)
                series["paired_heights_known"] = supported
                series.update(conductance=flags, thickness_m=record["sampled_m"])
                cases[month] = series
    return output


if __name__ == "__main__":
    data = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(data, allow_nan=False, indent=2) + "\n")
    for site, months in data["sites"].items():
        for date, r in months.items():
            if r["eligible"]:
                s = r["segments"]
                print(
                    site,
                    date,
                    round(r["thickness_m"], 2),
                    [
                        (
                            k,
                            s[k]["pairs"],
                            *[
                                round(
                                    s[k]["directions"][m]["0.0"].get(
                                        "lower_over_mean", -1
                                    ),
                                    3,
                                )
                                for m in ("flood", "ebb")
                            ],
                        )
                        for k in ("full", "saline", "other")
                    ],
                    r["all_slower"],
                )
            else:
                print(site, date, "insufficient")
