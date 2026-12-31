"""Translate the observation reference once, without recentering the forecast."""

import argparse
import csv
from hashlib import sha256
from math import fsum, isclose, sqrt
from pathlib import Path

PRIOR = Path(__file__).resolve().parent.parent / "fork_stage_offsets_20261231"
DIGEST = {
    "coverage": "85b38fdf7850fceed0484166e924b46583a74cdbd294f8fe1987203706f38fe9",
    "errors": "9bb6a98a9383cfc79bdfa6b26cf5d133e7ee7a56db221f1b6f35dd63cbea3ff7",
}
FOOT = 0.3048


def offset(site, datum):
    if (site, datum) == ("FPT", "local-NGVD29"):
        return -100.0 * FOOT, (-100.0 + 2.477) * FOOT
    if (site, datum) == ("SDC", "NAVD88"):
        return 0.0, 0.0
    raise ValueError("unsupported site and vertical reference")


def correct(raw, mean, zero):
    # The signed error is simulated minus measured. Add the datum shift to
    # the measurement, so its contribution to the residual has opposite sign.
    variance = fsum((raw * raw, -mean * mean))
    if variance < -1.0e-10:
        raise ValueError("impossible second moment")
    return sqrt(max(variance, 0.0) + (mean - zero) ** 2)


def rows(name):
    p = PRIOR / (name + ".csv")
    assert sha256(p.read_bytes()).hexdigest() == DIGEST[name]
    with p.open() as f:
        return [
            r
            for r in csv.DictReader(f)
            if r["site"] in ("FPT", "SDC") and r["position"] == "USBR"
        ]


def translate():
    coverage = {(r["site"], r["method"]): r for r in rows("coverage")}
    shifts = {"FPT": "local-NGVD29", "SDC": "NAVD88"}
    result = []
    for r in rows("errors"):
        site = r["site"]
        method = r["method"]
        mean = float(r["raw_mean_m"])
        raw = float(r["raw"])
        local, adjusted = offset(site, shifts[site])
        trained = float(coverage[site, "base"]["offset_m"])
        if r["period"] == "all":
            record = coverage[site, method]
            launches = r["starts"].split()
            weights = [int(record[d + "_n"]) for d in launches]
            assert sum(weights) == int(r["n"])
            corrected = fsum(
                (float(record[d + "_mean_m"]) - adjusted) * n
                for d, n in zip(launches, weights, strict=True)
            ) / sum(weights)
            assert isclose(corrected, mean - adjusted, abs_tol=1.0e-10)
        revised = correct(raw, mean, adjusted)
        prior = correct(raw, mean, trained)
        if r["prior_base"]:
            assert isclose(prior, float(r["prior_base"]), abs_tol=1.0e-9)
        if site == "SDC":
            assert isclose(revised, raw, abs_tol=1.0e-10)
        result.append(
            {
                **r,
                "zero_only_rms": correct(raw, mean, local),
                "reference_shift": adjusted,
                "datum_mean_m": mean - adjusted,
                "datum_rms": revised,
                "trained_rms": prior if r["span"] == "later" else None,
            }
        )
    return result


def compare(values):
    later = {
        (r["omitted"], r["method"]): r
        for r in values
        if r["site"] == "FPT" and r["period"] == "all" and r["span"] == "later"
    }
    choices = sorted({d for d, _ in later})
    assert len(choices) == 5 and "all" in choices
    summary = []
    for field in ("raw", "zero_only_rms", "datum_rms", "trained_rms"):
        for method in ("paired", "coupled", "week_half", "week_day", "ten_day"):
            gains = {}
            for d in choices:
                a, b, m = (later[d, k] for k in ("base", "dsm", method))
                assert (
                    a["n"] == b["n"] == m["n"]
                    and a["starts"] == b["starts"] == m["starts"]
                )
                gains[d] = min(float(a[field]), float(b[field])) - float(m[field])
            summary.append(
                {
                    "field": field,
                    "method": method,
                    **gains,
                    "wins": sum(v > 0 for v in gains.values()),
                    "consistent": min(gains.values()) > 0,
                }
            )
    return summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    dest = p.parse_args().out
    data = translate()
    report = compare(data)
    dest.mkdir(mode=0o700)
    for filename, table in (("reference.csv", data), ("changes.csv", report)):
        with (dest / filename).open("x", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(table[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(table)
        print(filename, len(table))
    print(
        "submetre check for historical controls by historical block",
        all(
            r["datum_rms"] < 1.0
            for r in data
            if r["site"] == "FPT"
            and r["method"] in ("base", "dsm")
            and r["omitted"] == "all"
            and r["period"] == "all"
        ),
    )


if __name__ == "__main__":
    main()
