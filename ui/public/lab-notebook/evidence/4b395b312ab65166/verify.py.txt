"""Verify the depth-method report against prior thermal and transport controls."""

import itertools
import json
import math
import re
import sys
from pathlib import Path

PATHS = ("surface", "mixed", "entrain", "work", "response")
LABELS = ("hold", "unheated") + PATHS + tuple(k + "_solar" for k in PATHS)
TRACKED = ("salt", *LABELS[1:])


def ensure(x, name):
    if not x:
        raise ValueError(name)


def near(a, b, tol=1e-10):
    ensure(math.isclose(a, b, abs_tol=tol, rel_tol=tol), f"{a} differs from {b}")


def exposure(d, earlier):
    ensure(d["depth"] > 0.0 and d["conductance"] > 0.0 and d["wind"] >= 0.0, "source support")
    rates = d["rates"]
    ensure(set(rates) == set(TRACKED), "missing power")
    ensure(set(d["weights"]) == {"entrain", "work"}, "penetration")
    near(rates["salt"], 0.0)
    near(rates["unheated"], 0.0)
    for path in PATHS[:-1]:
        near(rates[path], earlier["initial"]["area_mean"])
        near(rates[path + "_solar"], rates["surface_solar"])
    for weights in d["weights"].values():
        near(sum(weights), 1.0)
        ensure(len(weights) == 4 and min(weights) >= 0.0, "negative penetration")
        ensure(all(x + 1e-10 >= y for x, y in itertools.pairwise(weights)), "deeper increase")


def check_report(r, prior, source, manifest):
    ensure(r["steps"] == prior["steps"] and 0 < r["max_fraction"] <= 0.6500000001, "clock")
    for key in (
        "initial_sha256",
        "control_sha256",
        "mean_target_sha256",
        "hours",
        "start",
        "finish",
    ):
        ensure(r[key] == prior[key], "changed forecast " + key)
    ensure(r["target_sha256"] == manifest["target_sha256"], "different target profile")
    ensure(r["source_relative"] < 1e-11 and r["response_gap"] < 1e-8, "missing heat")
    ensure(set(r["summary"]) == set(LABELS), "missing method")
    for summary in r["summary"].values():
        ensure(
            summary["low"] <= summary["high"] and re.fullmatch("[a-f0-9]{64}", summary["sha256"]),
            "summary",
        )
    ensure(set(r["ledger"]) == set(TRACKED), "ledger")
    for name, ledger in r["ledger"].items():
        scale = max(ledger["scale"], 1.0)
        balance = ledger["initial"] - ledger["final"] + ledger["external"] + ledger["source"]
        ensure(
            abs(balance) / scale < 5e-12 and ledger["maximum_relative"] < 5e-12, "scalar balance"
        )
        if name in ("unheated", "salt"):
            near(ledger["source"], 0.0)
        elif not name.startswith("response"):
            ref = "surface_solar" if name.endswith("_solar") else "surface"
            near(r["ledger"][ref]["source"], ledger["source"])
        if name not in ("salt", "unheated"):
            near(ledger["initial"], r["ledger"]["unheated"]["initial"])
    sites = set(prior["scores"])
    ensure(
        len(sites) == 23 and sites == set(r["scores"]) == set(r["profiles"]) == set(r["exposure"]),
        "coverage",
    )
    for key in sites:
        exposure(r["exposure"][key], source["regions"][key])
        score = r["scores"][key]
        profile = r["profiles"][key]
        ensure(set(score) == set(profile) == set(LABELS), "mask support")
        for name, stats in score.items():
            rms = stats["volume_rms"]
            ensure(rms >= abs(stats["volume_bias"]) - 1e-10 and stats["area_rms"] >= 0.0, "RMS")
            if rms > 0.0:
                near(stats["bias_fraction"], (stats["volume_bias"] / rms) ** 2)
            p = profile[name]
            ensure(
                p["profile"] >= rms - 1e-10 and p["top"] >= 0.0 and p["bottom"] >= 0.0, "layer RMS"
            )
            ensure(
                p["profile"] ** 2 + 1e-10 >= 0.25 * (p["top"] ** 2 + p["bottom"] ** 2),
                "layer extremes",
            )
        for current, control in (
            ("hold", "hold"),
            ("unheated", "unheated"),
            ("surface", "surface_signed"),
            ("mixed", "mixed_signed"),
            ("surface_solar", "surface_signed_solar"),
            ("mixed_solar", "mixed_signed_solar"),
        ):
            for field in ("volume_rms", "volume_bias", "area_rms"):
                near(score[current][field], prior["scores"][key][control][field])
        if r["hours"] == 4 and r["finish"] <= "2026-12-31T15:00:00Z":
            for name in PATHS:
                near(score[name]["volume_rms"], score[name + "_solar"]["volume_rms"])


def check(data, source, prior, control):
    json.dumps(data, allow_nan=False)
    ensure(data["source"] == prior["source"] == source["source"], "different archived rates")
    for k in ("wind_sha256", "anchor_sha256"):
        ensure(re.fullmatch("[a-f0-9]{64}", data[k]), "invalid identity")
    ensure(len(data["sigma"]) == 4, "vertical groups")
    for v in data["sigma"]:
        near(v, 0.25)
    ensure(data["counts"] == prior["counts"] == control["counts"], "clock")
    rows = data["windows"]
    ensure(len(rows) == 4, "restart")
    for i, r in enumerate(rows):
        check_report(r, prior["windows"]["4"][i], source, control["trials"]["4"]["windows"][i])
    print(
        "Verified all 23 mask profiles, six controls, 12 treatments, four windows and source ledgers."
    )


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else here
    previous = here.parent / "bay_pressure_heat_20261231"
    check(
        json.loads((out / "delivery.json").read_bytes()),
        json.loads((previous / "surface.json").read_bytes()),
        json.loads((previous / "forcing.json").read_bytes()),
        json.loads((here.parent / "bay_pressure_march_20261231" / "common.json").read_bytes()),
    )
