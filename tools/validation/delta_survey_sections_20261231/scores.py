"""Score the locked physical reads at the original matched instants."""
import argparse
from collections import defaultdict
import csv
from pathlib import Path
from statistics import mean

import numpy as np

from sections import HERE, LEVELS, STATIONS, digest, read, require, write
from seal import CASES
from compare import BANDS, components, paired_reference, readings

PHYSICAL = ("channel", "cell", "mapped_cell", "footprint")
FOCUS = ("SSI", "TPP")


def compare(archive, previous, survey, locked, package):
    receipt = read(locked / "section-lock.json")
    for f in [HERE / "sections.py", HERE / "footprint.py", Path(__file__), survey, previous / "sealed.json"]:
        require(digest(f) == receipt["dependencies"][f.name], "changed dependency")
    positions = read(survey)["cross_sections"]
    earlier = read(previous / "sealed.json")
    mapping = read(STATIONS)["mapping"]
    benchmark = paired_reference(package)
    reference_names = read(HERE.parent / "salinity_matched_reference/plan.json")["stations"]
    rows = []
    for case in CASES:
        meta = receipt["cases"][case]
        record = earlier["runs"][case]
        file, old = [d / (case + ".npz") for d in (locked, previous)]
        require(digest(file) == meta["sha256"] and digest(old) == meta["prior"] == record["sha256"], "forecast")
        with np.load(file) as f, np.load(old) as src:
            now = {k: f[k] for k in f.files}
            prior = {k: src[k] for k in src.files}
        for field in ["times", "sites"]:
            np.testing.assert_array_equal(now[field], prior[field])
        names, obs, hold = readings(archive, case, prior, mapping, record["issue"])
        ref = np.full(obs.shape, np.nan)
        if case in benchmark:
            item = benchmark[case]
            cols = [names.index(n) for n in reference_names]
            np.testing.assert_array_equal(item["times"], prior["times"])
            np.testing.assert_array_equal(item["observed"], obs[:, cols])
            ref[:, cols] = item["raw_qual"]
        h = (now["times"] - record["issue"]) / 3600.
        for j, site in enumerate(now["sites"]):
            if site not in positions:
                continue
            spec = positions[site]
            for level, height in LEVELS.items():
                if spec["planes"][level]["status"] != "accepted":
                    require(np.isnan(now[level][:, j]).all(), "unsupported station estimate")
                    continue
                for band, (lo, hi) in BANDS.items():
                    times = (h > lo) & (h <= hi)
                    mask = times & np.isfinite(obs[:, j])
                    indices = np.flatnonzero(mask)
                    hours = len(set(indices // 4))
                    if hours < .8 * (times.sum() // 4):
                        continue
                    row = dict(level=level, case=case, site=str(site), cohort=spec["registered_cohort"],
                               marker_wet=spec["bed_at_marker_m"] is not None and spec["bed_at_marker_m"] < height,
                               band=band, n=len(indices), hours=hours)
                    vectors = dict(channel=prior["channel"][:, j], cell=prior["cell"][:, j],
                                   mapped_cell=now["mapped_cell"][:, j], footprint=now[level][:, j],
                                   persistence=np.full(len(h), hold[j]), qual=ref[:, j])
                    for label, vector in vectors.items():
                        if not np.isfinite(vector[mask]).all():
                            require(label not in PHYSICAL, "missing supported arm")
                            continue
                        rows.append(dict(row, arm=label, **components(vector[mask] - obs[mask, j], indices)))
    return rows


def summarize(rows):
    grouped = defaultdict(dict)
    for row in rows:
        grouped[(row["level"], row["case"], row["site"], row["band"])][row["arm"]] = row
    suites = defaultdict(list)
    for (level, case, site, band), data in grouped.items():
        tag = f"{level}/{band}/"
        suites[tag + "all"].append(data)
        suites[tag + (site if site in FOCUS else "other")].append(data)
        if site != "SSI":
            suites[tag + "without_SSI"].append(data)
        if data["channel"]["marker_wet"]:
            suites[tag + "wet_marker"].append(data)
        if data["channel"]["cohort"] == "reserved":
            suites[tag + "reserved"].append(data)
        if "qual" in data:
            suites[tag + "paired_qual"].append(data)
    report = {}
    for tag, pairs in suites.items():
        stats = {}
        for arm in (*PHYSICAL, "qual", "persistence"):
            subset = [p for p in pairs if arm in p]
            if not subset:
                continue
            outcome = dict(n=len(subset), sites=sorted({p[arm]["site"] for p in subset}),
                           samples=sum(p[arm]["n"] for p in subset))
            for metric in ("rms", "sustained", "variation", "bias"):
                outcome[metric] = mean(p[arm][metric] for p in subset)
            for baseline in ("channel", "persistence", "qual"):
                both = [p for p in subset if baseline in p]
                if not both or baseline == arm:
                    continue
                outcome["vs_" + baseline] = dict(
                    n=len(both), wins=sum(p[arm]["rms"] < p[baseline]["rms"] for p in both),
                    worse_5=sum(p[arm]["rms"] > 1.05 * p[baseline]["rms"] for p in both),
                    a=mean(p[arm]["rms"] for p in both), b=mean(p[baseline]["rms"] for p in both))
            stats[arm] = outcome
        report[tag] = stats
    return report


def report(archive, previous, survey, locked, package, output):
    rows = compare(archive, previous, survey, locked, package)
    stats = summarize(rows)
    output.mkdir(exist_ok=False)
    write(output / "scores.json", stats)
    with (output / "section-errors.csv").open("x", newline="") as f:
        table = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        table.writeheader()
        for row in rows:
            table.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in row.items()})
    for group, arms in stats.items():
        if group.startswith("mid/full"):
            print(group, arms["channel"]["n"], [(k, round(v["rms"], 2)) for k, v in arms.items()])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("archive", "previous", "survey", "locked", "package", "output"):
        p.add_argument(key, type=Path)
    report(**vars(p.parse_args()))
