"""Match the upstream replay against published NOAA SSCOFS temperatures, hour by hour."""
import argparse
from collections import defaultdict
from pathlib import Path

from arrival import DAY, HERE, METHODS, read, rounded, save, src, trials
from intake_columbia import checked, utc
from longview import SHORT, agency_hours, bounds, combine, supported
from longview_sources import extract_profile


def origins():
    scores = read(HERE / "arrival.json")
    for season in src.DATES:
        sets = [set(scores[f"{season}-{h}"]["starts"]["2026"]) for h in (2, 6)]
        for cycle in sorted(sets[0] & sets[1]):
            yield season, cycle


def capture(folder):
    inventory = read(src.PRIOR / "inventory.json")
    receipts = checked(folder, "fetch.jsonl")
    profiles = {}
    for season, c in origins():
        date = utc(c)[:10].replace("-", "")
        name = f"sscofs-{date}-03.nc"
        if name not in receipts:
            profiles[str(c)] = dict(cycle=c, unavailable=True)
            continue
        ref = receipts[name]
        assert ref["url"].startswith("https://noaa-nos-ofs-pds.s3.amazonaws.com/sscofs/netcdf/")
        profiles[str(c)] = extract_profile(folder / name, c, ref, inventory)
    return dict(receipts=receipts, profiles=profiles)


def decide(starts, results):
    failures = []
    if sum(x["sufficient"] for x in starts) < 6:
        failures.append("insufficient starts")
    for day, g in results.items():
        if not g["n"]:
            failures.append(day + " missing")
            continue
        limit = 0.95 if day == "1-3" else 1.05
        for name, err in [("hold", g["held"]["rmse"]), ("best case profile", g["profile_minimum_rms"])]:
            if g["upstream"]["rmse"] > limit * err or (day == "1-3" and not err):
                failures.append(day + " vs " + name)
    return failures


def evaluate(profiles, series, cycles):
    grouped = defaultdict(list)
    starts = []
    for c in cycles:
        profile = profiles[str(c)]
        assert c == profile["cycle"]
        official, eligible = agency_hours(profile)
        matched = [0, 0, 0]
        possible = [sum(c + d * DAY < t <= c + (d + 1) * DAY for t in eligible) for d in range(3)]
        for t, (val, lo, hi) in official.items():
            obs, prediction = series[c][t]
            if obs is None:
                continue
            day = (t - c - 1) // DAY
            matched[day] += 1
            grouped[day + 1].append((c, t, obs, prediction | dict(noaa=val, bounds=bounds(obs, lo, hi))))
        starts.append(dict(cycle=c, eligible=possible, matched=matched, sufficient=supported(matched, possible)))
    groups = combine(grouped, SHORT, (*METHODS, "noaa"))
    return rounded(dict(scores=groups, starts=starts, failures=decide(starts, groups)))


def calculate():
    original = read(HERE / "arrival.json")
    archive = read(HERE / "profiles.json")
    assert set(archive["profiles"]) == {str(c) for _, c in origins()}
    out = {}
    for name, result, series in trials():
        assert original[name] == result
        cycles = [c for season, c in origins() if name.startswith(season)]
        out[name] = evaluate(archive["profiles"], series, cycles)
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, nargs="?")
    args = p.parse_args()
    if args.folder:
        save(HERE / "profiles.json", capture(args.folder))
    report = calculate()
    save(HERE / "agency.json", report)
    for label, data in report.items():
        print(label, sum(row["sufficient"] for row in data["starts"]), data["failures"])
        for k, g in data["scores"].items():
            print(k, g["n"], [round(g[m]["rmse"], 4) for m in ("held", "local", "upstream", "noaa")],
                  g["profile_minimum_rms"], g["profile_maximum_rms"])
