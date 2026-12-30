"""Matched trial checks. No decisions are based on pooled quarters alone."""

import json
import sys
from pathlib import Path

import anchor
import numpy as np
import replay
from river_events import SPECS, event, observations
from shelter import MODES


def trusted(folder, modes, d):
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"][d]
    reports = {}
    profiles = {}
    for mode in modes:
        path = folder / f"{d}-{mode}"
        summary = json.loads(path.with_suffix(".json").read_bytes())
        reports[mode] = summary
        if (
            summary["water"] != ref["water_sha256"]
            or summary["source"] != ref["input_sha256"]
            or abs(summary["local"]["error_kg"]) > 1e-5
            or summary["closure"]["relative_error"] > 1e-7
            or summary["issue"] != reports["both"]["issue"]
        ):
            raise ValueError("Issue or closure changed")
        with np.load(path.with_suffix(".npz")) as z:
            np.testing.assert_array_equal(
                z["times"], np.arange(ref["issue"] + 900, ref["last"] + 1, 900)
            )
            assert z["sites"].tolist() == list(SPECS)
            values = z["ssc"].astype(float)
            if values.min() < 0 or not np.isfinite(values).all():
                raise ValueError("Negative or invalid concentration")
            profiles[mode] = values
    for name in ("both", "zero"):
        if reports[name]["channel_hash"] != ref["sediment"]["channel_sha256"]:
            raise ValueError("Replay control changed")
        np.testing.assert_array_equal(profiles["both"], profiles[name])
    return profiles, reports


def compare(web, folder, modes):
    cases = {(d, s): p for d, s, p in observations(web) if d in replay.DATES}
    sample = anchor.field.read_samples()
    manifest = json.loads(replay.REFERENCE.read_bytes())
    rows = {}
    reports = {}
    for d in replay.DATES:
        raw, reports[d] = trusted(folder, modes, d)
        for i, s in enumerate(SPECS):
            _, optical, proxy, flow, _ = cases[d, s]
            lab = anchor.sample_support(
                sample, SPECS[s], manifest["inputs"][d]["issue"]
            )
            label = event(optical[100:], 6)[0]
            valid = label >= 0
            prior = proxy[:100][np.isfinite(proxy[:100])]
            values = {k: x[:, i] for k, x in raw.items()}
            if len(prior):
                values["hold"] = np.full(len(valid), prior[-1])
            groups = {
                "all": valid,
                "early": valid & (np.arange(len(valid)) < 672),
                "late": valid & (np.arange(len(valid)) >= 672),
                "ordinary": label == 0,
                "high": label > 0,
                "sustained": label == 4,
            }
            if flow is not None:
                groups["unpaired_flow"] = valid & ~np.isfinite(flow[100:])
            scores = {}
            rows[d, s] = {"sample": lab, "n": int(valid.sum()), "scores": scores}
            for k, ix in groups.items():
                if ix.any():
                    scores[k] = {
                        m: anchor.mud.errors(z[ix], proxy[100:][ix])
                        for m, z in values.items()
                    }
            for k in ("25", "50", "75"):
                if valid.any():
                    r = lab["ratios"].get(k, 1.0)
                    scores["optics" + k] = {
                        m: anchor.mud.errors(
                            z * r if m == "hold" else z, proxy[100:] * r
                        )
                        for m, z in values.items()
                    }
    return rows, reports


def summarize(rows, modes):
    def combine(group="all", paired=False, skip=None):
        pairs = [
            (s, v["scores"][group])
            for (d, s), v in rows.items()
            if group in v["scores"]
            and skip not in (d, s)
            and (not paired or "hold" in v["scores"][group])
        ]
        return {
            k: anchor.weights((s, opts[k]) for s, opts in pairs)
            for k in ((*modes, "hold") if paired else modes)
        }

    groups = sorted({k for x in rows.values() for k in x["scores"]})
    all_tests = {g: combine(g) for g in groups}
    paired = {g: combine(g, True) for g in groups}
    omissions = {k: combine(skip=k) for k in (*replay.DATES, *SPECS)}

    def beats(row, m, reference="both"):
        return all(row[m][k] < row[reference][k] for k in anchor.K)

    passes = {}
    for m in modes[2:]:
        losses = [
            f"{d}-{s}"
            for (d, s), v in rows.items()
            if v["n"]
            and any(
                v["scores"]["all"][m][k] > 1.01 * v["scores"]["all"]["both"][k]
                for k in anchor.K
            )
        ]
        local = [v["scores"] for (d, s), v in rows.items() if s == "OH4" and v["n"]]
        checks = {
            "all": beats(all_tests["all"], m),
            "paired": beats(paired["all"], m),
            "last": beats(paired["all"], m, "hold"),
            "station": not losses,
            "old": len(local) >= 2
            and all(
                g in x and beats(x[g], m) for x in local for g in ("sustained", "all")
            ),
            "omit": all(beats(x, m) for x in omissions.values()),
            "optical": all(
                beats(all_tests["optics" + q], m) for q in ("25", "50", "75")
            ),
            "weeks": all(beats(all_tests[w], m) for w in ("early", "late")),
        }
        passes[m] = {"checks": checks, "passes": all(checks.values()), "losses": losses}
    return {
        "all": all_tests,
        "paired": paired,
        "omissions": omissions,
        "stations": {d + "-" + s: row for (d, s), row in rows.items()},
        "guards": passes,
    }


def run(web, folder):
    rows, replays = compare(web, folder, MODES)
    results = summarize(rows, MODES)
    results["replays"] = replays
    directions = {}
    for d in replay.DATES:
        directions[d] = json.loads((folder / f"{d}-directions.json").read_bytes())
        bases = replays[d]
        for k, values in directions[d].items():
            np.testing.assert_allclose(
                values["total_release_kg"],
                bases[k]["closure"]["eroded_kg"]
                - bases["both"]["closure"]["eroded_kg"]
                + directions[d]["zero"]["total_release_kg"],
                rtol=1e-9,
                atol=1e-5,
            )
    results["classification"] = directions
    criteria = {}
    for mode in ("low", "lee", "full", "relax"):
        criteria[mode] = {
            trial: all(
                results["all"]["all"][mode][m] < results["all"]["all"][trial][m]
                for m in anchor.K
            )
            for trial in ("isotropic", "direct")
        }
    results["contrast"] = criteria
    results["directional_support"] = all(
        all(z.values()) and results["guards"][k]["passes"] for k, z in criteria.items()
    )
    return results


def display(results):
    for mode, metrics in results["all"]["all"].items():
        print(
            mode,
            round(metrics["mae"], 5),
            round(metrics["rmse"], 5),
            [
                round(
                    results["stations"][d + "-OH4"]["scores"]["sustained"][mode][
                        "rmse"
                    ],
                    4,
                )
                for d in ("11-02", "11-19")
            ],
            results["guards"].get(mode, {}).get("losses", []),
        )


if __name__ == "__main__":
    result = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    display(result)
