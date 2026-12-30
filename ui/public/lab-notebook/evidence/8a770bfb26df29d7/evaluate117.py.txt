"""Evaluate every intervention against all available optical pairs, with prior agreement."""

import json
import sys
import tomllib
from pathlib import Path
from unittest.mock import patch

import compare216
import numpy as np
from compare import node_report
from score_mud import archive, evaluate, optics
from sources117 import CASES, DATES, LOCKED, PRIOR, REFERENCE, ROOT


def grouped(data, names):
    rows = {}
    for day, item in data.items():
        rows[day] = {"sites": {}}
        for site, d in item["sites"].items():
            scores = d["scores"]
            rows[day]["sites"][site] = {
                "scores": {**scores, "original": scores["paired"]}
            }
    with patch.object(
        compare216, "CASES", tuple(key for key in names if key != "paired")
    ):
        result = compare216.grade(rows)
    result["paired"] = result.pop("original")
    return result


def support(obs, date):
    ref = json.loads(REFERENCE.read_bytes())
    period = ref["inputs"][date]
    ticks = np.arange(period["issue"] - 99 * 900, period["last"] + 1, 900)
    rows = archive(obs, date, ref)
    specs = tomllib.loads((ROOT / "regions/sf-bay-delta/dsm2.toml").read_text())[
        "sediment_checks"
    ]
    return ticks[100:], {k["site"]: optics(k, rows, ticks) for k in specs}


def attribution(y):
    """Two orderings of a bare spin-up with an identically zero result at zero supply."""
    parent = y["paired"]
    boundary = y["bare"]
    seed = y["seed_only"]
    # Both disabled leaves no sediment: a bare bed and zero concentrations everywhere.
    inherited = 0.5 * (seed + parent - boundary)
    incoming = 0.5 * (boundary + parent - seed)
    np.testing.assert_allclose(inherited + incoming, parent, atol=1.0e-10)
    return {
        "seed": inherited,
        "incoming": incoming,
        "interaction": parent - boundary - seed,
    }


def record(work, obs, d, names, prior):
    t, field = support(obs, d)
    before = prior[d]
    docs = {}
    vals = {}
    routed = {}
    for m in names:
        folder = work / m
        info = json.loads((folder / (d + ".json")).read_bytes())
        assert info["mode"] == m and info["water"] == before["water_override"]
        assert info["closure"]["relative_error"] < 1.0e-7
        ctl = before["ledger"]["combined"]
        if m == "paired":
            assert (
                info["channel_hash"] == ctl["channel_hash"]
                and info["closure"] == ctl["closure"]
            )
        if m in ("paired", "no_new", *LOCKED):
            assert info["issue"] == ctl["issue"]
        docs[m] = info
        routed[m] = node_report(folder / (d + "-node.npz"))
        with np.load(folder / (d + ".npz")) as saved:
            np.testing.assert_array_equal(t, saved["times"])
            assert list(field) == saved["sites"].tolist()
            vals[m] = saved["ssc"].astype(float)
            assert np.all(np.isfinite(vals[m])) and vals[m].min() >= 0.0
    results = {}
    for i, (site, (y, meta)) in enumerate(field.items()):
        old = before["sites"][site]
        assert meta == old["observations"]
        estimates = {k: v[:, i] for k, v in vals.items()}
        scores = {k: evaluate(v, y) for k, v in estimates.items()}
        for k, item in old["scores"]["combined"].items():
            if k != "absolute_change_mg_l":
                assert scores["paired"][k] == item
        row = results[site] = {"observations": meta, "scores": scores}
        if "hold" in old:
            row["hold"] = old["hold"]
        row["effects"] = {}
        extras = attribution(estimates) if "seed_only" in names else {}
        for window, valid in (
            ("all", np.isfinite(y)),
            ("week1", np.isfinite(y) & (np.arange(len(y)) < 7 * 96)),
            ("week2", np.isfinite(y) & (np.arange(len(y)) >= 7 * 96)),
        ):
            if not valid.any():
                continue
            facts = row["effects"][window] = {
                "observations": int(valid.sum()),
                "differences": {},
            }
            for name, v in {
                **{m: estimates["paired"] - e for m, e in estimates.items()},
                **extras,
            }.items():
                sample = v[valid]
                facts["differences"][name] = {
                    "mean": float(sample.mean()),
                    "rms": float(np.mean(sample**2) ** 0.5),
                    "minimum": float(sample.min()),
                    "maximum": float(sample.max()),
                }
    return {"ledger": docs, "flux": routed, "sites": results}


def summarize(work, obs, out, names):
    previous = json.loads(PRIOR.read_bytes())["cases"]
    data = {day: record(work, obs, day, names, previous) for day in DATES}
    metrics = grouped(data, names)
    assert (
        sum(
            v["observations"]["measured"]
            for r in data.values()
            for v in r["sites"].values()
        )
        == 17745
    )
    for key in names:
        r = metrics[key]
        h = [row["sites"]["HOL"]["scores"][key] for row in data.values()]
        values = [v["error"]["all"]["mean_model"] for v in h] + [
            v["error"]["all"]["rmse"] for v in h
        ]
        print(
            "|",
            key,
            "|",
            " | ".join(
                f"{v:.4f}"
                for v in values
                + [
                    r["errors"]["all"]["mae"],
                    r["errors"]["all"]["rmse"],
                    r["other_four"]["rmse"],
                ]
            ),
            "|",
            r.get("stations_better_both"),
            r.get("stations_worse_both"),
            r.get("all_errors_pass"),
        )
        print(
            "centered",
            np.round([v["blocks"]["all"]["fast_rmse"] for v in h], 4),
            "reserved",
            np.round([x["ledger"][key]["retained_kg"] for x in data.values()], 1),
        )
    for day, v in data.items():
        h = v["sites"]["HOL"]
        print(day, "initial", v["ledger"]["paired"]["first"])
        for name, q in h["effects"].items():
            print(name, {k: round(z["mean"], 4) for k, z in q["differences"].items()})
    print(
        "max closure",
        max(
            x["closure"]["relative_error"]
            for v in data.values()
            for x in v["ledger"].values()
        ),
    )
    for n, v in (("results", data), ("summary", metrics)):
        (out / (n + ".json")).write_text(
            json.dumps(v, allow_nan=False, indent=2 if n == "summary" else None) + "\n"
        )


if __name__ == "__main__":
    summarize(*map(Path, sys.argv[1:4]), sys.argv[4:] or CASES)
