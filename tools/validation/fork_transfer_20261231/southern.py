"""Apply the frozen path mechanisms at the southern gauges without viewing measured outcomes."""
import argparse
import json
from pathlib import Path

import numpy as np
from impedance import OPTIONS, advance
from project import RECEIPTS, SURVEY
from shear_score import X, get, digest, CASES, SITES

SHAS = {
    **RECEIPTS,
    "08-19": "e8067cabaefbe3826f909888342e134a4c4606d5523ec7e2c0e50476e81995f9",
    "09-18": "3f7bb984e9db68c276e735152125b8a255601435bf24ee068ff1bf011f229022",
    "10-18": "7748c06c8da72ef0d6c3f77d008e33033dfc6f54d1ed8311a153c4abd3f0f3e6",
    "11-19": "be7abd7a46236df94b08f9097e3d6e2a859aa85fad22a5cec29df1aa89efe17d",
}
DEPTHS = ("1", "0")


def eligible(sections, elevation, scope):
    result = {}
    for name in scope:
        if name not in sections:
            continue
        reach = sections[name][elevation]
        assert reach["channel"] == SITES[name][0]
        transects = [
            s if (s and s["coverage"] >= .8 and min(s["area"] + s["conveyance"]) > 0.
                  and abs(k) * s["width"] < 3.) else None
            for s, k in zip(reach["transects"], reach["k_m_inv"])
        ]
        if sum(map(bool, transects)) >= 16 and reach["axis_in_water"] == 1.:
            result[name] = {"reach": dict(reach, transects=transects)}
    return result


def generate(day, destination, plans):
    checksum = digest(X / "turnerfork" / (day + ".npz"))
    if checksum != SHAS[day]:
        raise ValueError("Projection mismatch")
    net, q, picks = get(day)
    checks = {}
    base = np.stack([np.column_stack((net[s + "q"], net[s + "z"])) for s in SITES], axis=1)
    data = dict(base=base, t=net["clock"])
    for elevation, surveyed in plans.items():
        names = list(surveyed)
        special = np.array([picks[list(SITES).index(s)] for s in names])
        for mode in OPTIONS:
            name = mode + "_" + elevation
            change, checks[name] = advance(net, q, picks, special, surveyed, mode, names, net["fractions"])
            data[name] = base + change
    out = destination / (day + ".npz")
    np.savez(out, **data)
    return dict(field=checksum, water=CASES[day]["water_sha256"], predictions=digest(out), closure=checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    path = SURVEY.with_name("sections.json")
    sha = digest(path)
    assert sha == "2fda70392f24b6431ef1846e88888c3499431cf17e9ccd4b39f36da3b8d5fdc0"
    sections = json.loads(path.read_text())
    plans = {"1": eligible(sections, "1", SITES)}
    plans["0"] = eligible(sections, "0", plans["1"])
    assert set(CASES) == set(SHAS)
    args.destination.mkdir()
    report = dict(survey=sha, treated={k: list(v) for k, v in plans.items()}, cases={})
    for day in CASES:
        report["cases"][day] = generate(day, args.destination, plans)
        print(day, "all pressure and energy checks passed", flush=True)
    (args.destination / "receipt.json").write_text(json.dumps(report, allow_nan=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
