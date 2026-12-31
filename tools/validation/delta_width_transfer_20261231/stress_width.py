"""Post-result sensitivity to a common response, station and date coverage."""

import argparse
import csv
import math
from pathlib import Path
from statistics import mean

from grade_tidal import clock, rms, write
from tidal_archive import DAY, EC

from width_clock import join
from width_rule import MODES


def alternatives(sample, shape):
    """Use the same availability mask. Mixture coefficients sum to one.

    Combining two errors this way equals mixing their original predictions
    before subtracting the common observation. No reading changes a weight.
    """
    v = dict(zip(MODES, sample.errors, strict=True))
    a = b = v["issued"]
    f = 0.0
    if shape["channel"] and sample.status in ("hourly", "trailing"):
        a, b, f = v["delay"], v["storage"], shape["rank"]
    if not math.isclose(v["rank"], (1 - f) * a + f * b, rel_tol=1e-11, abs_tol=1e-8):
        raise ValueError("inconsistent geometry mixture")
    return {
        "issued": v["issued"],
        "rank": v["rank"],
        "storage": b,
        "equal": (a + b) / 2,
        "reverse": f * a + (1 - f) * b,
    }


def cases(samples, confirmed):
    sites = sorted(samples)
    dates = sorted({d for rows in samples.values() for d, _ in rows})
    yield "all", "", sites, None
    for s in sites:
        yield "omit_site", s, [k for k in sites if k != s], None
    for date in dates:
        yield "omit_date", clock(date * DAY)[:10], sites, date
    for group in [("ANH", "EMM"), ("ANH", "EMM", "GLC", "RVB")]:
        yield "omit_group", "+".join(group), [k for k in sites if k not in group], None
    yield "confirmed", "", sorted(confirmed), None


def report(records, locations, control):
    for day in (1, 2):
        samples = {}
        confirmed = []
        for (parameter, site), rows in records.items():
            if parameter != EC:
                continue
            days = [s for s in rows if s.day == day]

            def info(s, site=site):
                return locations[EC, site, s.pub]

            if all(info(s)["location"] == "confirmed" for s in days):
                confirmed.append(site)
            samples[site] = [(s.pub // DAY, alternatives(s, info(s))) for s in days]
        for check, excluded, sites, omit in cases(samples, confirmed):
            selected = {k: [r for d, r in samples[k] if d != omit] for k in sites}
            if any(not rows for rows in selected.values()):
                raise ValueError("station support changed")
            result = {
                "day": day,
                "check": check,
                "omitted": excluded,
                "sites": len(sites),
                "pairs": sum(map(len, selected.values())),
            }
            for label in ("rank", "issued", "storage", "equal", "reverse"):
                errors = [rms(r[label] for r in rows) for rows in selected.values()]
                result[label] = mean(errors)
                if label != "rank":
                    result[label + "_minus_rank"] = result[label] - result["rank"]
                if check == "all" and label in ("rank", "issued"):
                    assert math.isclose(
                        result[label], control[day, label], rel_tol=1e-10
                    )
            yield result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("tables", type=Path)
    args = parser.parse_args()
    with (args.tables / "totals.csv").open(encoding="utf8") as f:
        control = {
            (1 if r["period"] == "first" else 2, r["mode"]): float(r["avg_error"])
            for r in csv.DictReader(f)
            if r["parameter"] == EC
        }
    records, locations, _, _ = join(args.store)
    write(args.tables / "stress.csv", report(records, locations, control))


if __name__ == "__main__":
    main()
