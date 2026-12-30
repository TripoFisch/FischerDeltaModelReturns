"""Site-only forecasts using exclusively pre-issue gauge anchors."""

import json
import sys
import tomllib
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import replay
import score as field
import score_mud as mud

CHOICES = ("channel", "hold", "median", "latest", "offset", "scale", "gated")
SCENARIOS = {
    "nominal": (0, None),
    "delay2": (8, None),
    "delay6": (24, None),
    "q25": (0, 25),
    "q50": (0, 50),
    "q75": (0, 75),
}
CODES = {v: k for k, v in field.SITES.items()}
K = ("mae", "rmse")


def gate(x, y, slots):
    # Each half must independently support an in-phase change. Centre
    # each half separately to avoid inflating agreement through a drift.
    for half in (slots < 50, slots >= 50):
        if half.sum() < 4:
            return 0.0
        a, b = x[half], y[half]
        if (a - np.median(a)) @ (b - np.median(b)) <= 0:
            return 0.0
    u, v = x - np.median(x), y - np.median(y)
    return float(np.clip((u @ v) / (u @ u), 0, 1)) if u @ u > 0 else 0.0


def anchor(past, warm, future, delay):
    """Exactly 100 earlier quarter-hours including issue. Mask delayed slots."""
    if past.shape != (100,) or warm.shape != (100,) or not 0 <= delay < 100:
        raise ValueError("Invalid anchor history")
    slots = np.flatnonzero(np.isfinite(past[: 100 - delay]))
    if not len(slots):
        return {}, {"n": 0}
    x, y = warm[slots], past[slots]
    xm, ym = np.median(x), np.median(y)
    gain = gate(x, y, slots)
    flat = np.full_like(future, ym)
    predictions = {
        "channel": future,
        "hold": np.full_like(future, y[-1]),
        "median": flat,
        "latest": np.maximum(0.0, future + y[-1] - x[-1]),
        "offset": np.maximum(0.0, future + ym - xm),
        "scale": future * ym / xm if xm > 0 else flat,
        "gated": np.maximum(0.0, ym + gain * (future - xm)),
    }
    return predictions, {
        "n": len(slots),
        "age_min": int(15 * (99 - slots[-1])),
        "model_median": xm,
        "observed_median": ym,
        "slope": gain,
    }


def sample_support(samples, spec, issue):
    # Require full lab date to have elapsed at least 90 days beforehand.
    cutoff = (
        (datetime.fromtimestamp(issue, UTC) - timedelta(days=90, hours=8))
        .date()
        .isoformat()
    )
    site = spec["site"]
    unit = spec["parameter"].split("_")[-1].upper()
    rows = [
        r
        for r in samples[CODES[site]]
        if r["cdec"]
        and not r["lower"]
        and r["unit"] == unit
        and r["analyzed"]
        and r["day"] <= r["analyzed"] < cutoff
    ]
    if len({r["day"] for r in rows}) != len(rows):
        raise ValueError("Multiple samples per day")
    quant = {}
    if len(rows) >= 10:
        factor = field.column(rows, "ssc") / field.regional(
            rows, "cdec", field.fixed_rules()[site]
        )
        quant = {str(q): np.percentile(factor, q) for q in (25, 50, 75)}
    return {
        "days": len(rows),
        "unit": unit,
        "cutoff_exclusive": cutoff,
        "ratios": quant,
    }


def evidence(folder, archive):
    samples = field.read_samples()
    manifest = json.loads(replay.REFERENCE.read_bytes())
    specs = tomllib.loads((replay.ROOT / "regions/sf-bay-delta/dsm2.toml").read_text())[
        "sediment_checks"
    ]
    for d in replay.DATES:
        ref = manifest["inputs"][d]
        ticks = np.arange(ref["issue"] - 99 * 900, ref["last"] + 1, 900)
        rows = mud.archive(archive, d, manifest)
        log = json.loads((folder / f"{d}-both.json").read_bytes())
        assert log["channel_hash"] == ref["sediment"]["channel_sha256"]
        assert (
            log["source"] == ref["input_sha256"] and log["water"] == ref["water_sha256"]
        )
        values = []
        for mode, times in (("warm", ticks[:100]), ("both", ticks[100:])):
            with np.load(folder / f"{d}-{mode}.npz") as state:
                np.testing.assert_array_equal(state["times"], times)
                assert [s["site"] for s in specs] == state["sites"].tolist()
                x = state["ssc"].astype(float)
                assert (
                    x.shape == (len(times), len(specs))
                    and x.min() >= 0
                    and np.isfinite(x).all()
                )
                values.append(x)
        for j, spec in enumerate(specs):
            site = spec["site"]
            unit = spec["parameter"].split("_")[-1].upper()
            data = mud.unpack(rows, site, 27 if unit == "NTU" else 221)
            raw, _ = mud.screen(data, ticks, unit)
            r = spec["relation"]
            z = 10 ** r["b"] * raw ** r["a"]
            check, meta = mud.optics(spec, rows, ticks)
            np.testing.assert_allclose(z[100:], check, equal_nan=True)
            assert (
                meta["measured"]
                == manifest["results"][d][site]["historical"]["optical"]["observed"]
            )
            support = sample_support(samples, spec, ref["issue"])
            yield d, site, support, z, *[v[:, j] for v in values]


def weights(records):
    """Average starts within a station, then average the stations."""
    valid = [(site, row) for site, row in records if row["n"]]
    if not valid:
        return {"n": 0}
    stations = sorted({st for st, _ in valid})
    means = {
        s: {k: np.mean([row[k] for site, row in valid if site == s]) for k in K}
        for s in stations
    }
    return dict(
        n=sum(row["n"] for _, row in valid),
        periods=len(valid),
        **{k: np.mean([m[k] for m in means.values()]) for k in K},
    )


def aggregate(rows, mode, full):
    def calc(endpoint="all", omit="", site=""):
        return weights(
            (s, info["scores"][mode][endpoint])
            for (d, s), info in rows.items()
            if omit not in (d, s) and (site == "" or site == s) and info["scores"]
        )

    group = {key: calc(key) for key in ("all", "early", "late", "drop_max")}
    group["stations"] = {s: calc(site=s) for s in CODES}
    if full:
        group["leave_out"] = {k: calc(omit=k) for k in (*replay.DATES, *CODES)}
        group["daily"] = [calc(str(i)) for i in range(1, 15)]
        for other in CHOICES[:3]:
            group["wins_" + other] = {
                k: sum(
                    int(v["scores"][mode]["all"][k] < v["scores"][other]["all"][k])
                    for v in rows.values()
                    if v["n"] and v["scores"]
                )
                for k in K
            }
    return group


def candidate(data, mode):
    current = data[mode]
    better = all(
        current[p][k] < data[other][p][k]
        for p in ("all", "early", "late")
        for other in CHOICES[:3]
        for k in K
    )
    failures = [
        site
        for site, row in current["stations"].items()
        if not row["n"]
        or row["rmse"]
        > 1.01 * min(data[m]["stations"][site]["rmse"] for m in ("hold", "median"))
    ]
    return {
        "aggregate": better,
        "guard_failures": failures,
        "passed": better and not failures,
    }


def evaluate(cases, delay, quant, full):
    rows = {}
    for d, s, lab, z, warm, future in cases:
        factor = lab["ratios"].get(str(quant), 1.0)
        predictions, history = anchor(z[:100] * factor, warm, future, delay)
        observed = z[100:] * factor
        n = int(np.isfinite(observed).sum())
        record = rows[d, s] = {"n": n, "factor": factor, "prior": history, "scores": {}}
        if not predictions or not n:
            record["unpaired_channel"] = mud.errors(future, observed)
            continue
        omitted = observed.copy()
        omitted[np.nanargmax(observed)] = np.nan
        windows = dict(mud.HALVES)
        if full:
            windows.update({str(k + 1): slice(96 * k, 96 * (k + 1)) for k in range(14)})
        for mode, estimate in predictions.items():
            assert np.isfinite(estimate).all() and np.min(estimate) >= 0
            scores = {
                k: mud.errors(estimate[w], observed[w]) for k, w in windows.items()
            }
            scores["drop_max"] = mud.errors(estimate, omitted)
            record["scores"][mode] = scores
    combined = {k: aggregate(rows, k, full) for k in CHOICES}
    return {
        "summary": combined,
        "guards": {k: candidate(combined, k) for k in CHOICES[3:]},
        "periods": {
            d + "-" + s: {
                **row,
                "scores": {
                    mode: {k: v for k, v in scores.items() if k in mud.HALVES}
                    for mode, scores in row["scores"].items()
                },
            }
            for (d, s), row in rows.items()
        }
        if full
        else {
            d + "-" + s: {"n": row["n"], "factor": row["factor"], "prior": row["prior"]}
            for (d, s), row in rows.items()
        },
    }


def run(folder, archive):
    cases = list(evidence(folder, archive))
    return {
        "field": {d + "-" + s: lab for d, s, lab, *_ in cases},
        "samples_sha256": replay.digest(field.ROOT / "samples.csv"),
        "trials": {
            name: evaluate(cases, delay, q, name == "nominal")
            for name, (delay, q) in SCENARIOS.items()
        },
    }


if __name__ == "__main__":
    out = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
    for scenario, trial in out["trials"].items():
        print(
            scenario,
            trial["summary"]["hold"]["all"]["n"],
            {
                mode: [round(float(v["all"][k]), 4) for k in K]
                for mode, v in trial["summary"].items()
            },
        )
    print(out["trials"]["nominal"]["guards"])
