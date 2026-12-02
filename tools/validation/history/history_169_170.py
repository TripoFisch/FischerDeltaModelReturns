"""#169 and #170: the historical experiments' results side by side, for each
way the model can be run (tools/validation/history/README.md).

Each WORK folder is one run of `fdmr_runner.experiment --experiments
experiments_history.toml`, on DWR's HYDRO (`--flows hydro`) or on our own
solver (`--flows ours`), with our own transport block beside QUAL
(`--transport`). So each experiment is judged four ways: QUAL on HYDRO's
flows (the dsm2 version), our block on HYDRO's, QUAL on our solver's, and our
block on our solver's (the ours version).

- **Mossdale tracer releases (#169).** Each release's share through each
  place, beside the Fischer Delta Model's (SJRG-24, Tables 2 and 3,
  ref:flowscience2005sjrg24), with the mean absolute difference in points.
  Neither model is the measure: a difference is a finding, recorded, not tuned to.
- **The 1977 Dutch Slough barrier (#170).** Each way's EC against EMP's
  grab samples and its salinity against USGS Polaris's, each at its own time;
  Dutch Slough's and Blind Point's chloride (EC by EMP's own 1977-78
  relation) beside DWR's Figure 17; the barrier's effect at Dutch Slough
  (without less with), for each way it is built (closed outright, or one-way
  through flapgates of two sizes); and HYDRO's or our solver's daily highest and lowest
  water against DWR's gauges.

usage (from python/):
  python ../tools/validation/history/history_169_170.py ../regions/sf-bay-delta \
      --work hydro=WORK_HYDRO --work ours=WORK_OURS --json history_169_170.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

# This checkout's own code first, whatever else the interpreter has installed.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))

from fdmr_runner import experiment  # noqa: E402

FILE = "experiments_history.toml"


def ways(work: Path, exp: dict, flows: str) -> dict[str, dict[str, dict]]:
    """{way: {scenario: series}} for one WORK folder: QUAL's, and each of our block's (transport_<key>.json)."""
    out: dict[str, dict[str, dict]] = {}
    for sc in exp["scenario"]:
        folder = work / exp["name"] / sc["name"]
        if (folder / "daily.json").exists():
            out.setdefault(f"qual on {flows}", {})[sc["name"]] = json.loads((folder / "daily.json").read_text())
        for p in sorted(folder.glob("transport_*.json")):
            out.setdefault(f"block {p.stem[len('transport_'):]} on {flows}", {})[sc["name"]] = json.loads(p.read_text())["series"]
    return out


def tracer_ways(work: Path, exp: dict, flows: str) -> dict[str, dict[str, dict]]:
    """{way: {scenario: {release: {section: percent}}}} from each scenario's tracer.json."""
    out: dict[str, dict[str, dict]] = {}
    for sc in exp["scenario"]:
        p = work / exp["name"] / sc["name"] / "tracer.json"
        if not p.exists():
            continue
        t = json.loads(p.read_text())
        out.setdefault(f"qual on {flows}", {})[sc["name"]] = t.get("qual", {})
        if "ours" in t:
            out.setdefault(f"block {t.get('ours_key', '')} on {flows}", {})[sc["name"]] = t["ours"]
    return out


def tracer_table(exp: dict, other: dict, by_way: dict) -> dict:
    rows, summary = [], {}
    for sc in exp["scenario"]:
        for rel in exp["release"]:
            for sec in exp["section"]:
                row = {"scenario": sc["name"], "release": rel["start"][:10], "section": sec["name"],
                       "fdm": other.get((sc["name"], rel["name"], sec["name"]))}
                for way, d in by_way.items():
                    v = d.get(sc["name"], {}).get(rel["name"], {}).get(sec["name"])
                    if v is not None and np.isfinite(v):
                        row[way] = v
                rows.append(row)
    for way in by_way:
        diffs = [abs(r[way] - r["fdm"]) for r in rows if way in r and r["fdm"] is not None]
        if diffs:
            summary[way] = {"pairs": len(diffs), "mean_abs_points": round(float(np.mean(diffs)), 2),
                            "largest_points": round(float(np.max(diffs)), 2)}
    return {"rows": rows, "against_fdm": summary}


def barrier_table(exp: dict, by_way: dict, samples: list[dict]) -> dict:
    out: dict = {"samples": {}, "summaries": {}, "effect_at": {}, "levels": {}}
    folder = Path(exp["dir"])
    measured = experiment.read_table(folder / "measured.csv", "quantity")
    for way, series in by_way.items():
        out["samples"][way] = experiment.score_samples(exp, series, samples)
        out["summaries"][way] = experiment.score_summaries(exp, series)
        without = next(s["name"] for s in exp["scenario"] if s.get("without"))
        for sc in (s["name"] for s in exp["scenario"] if not s.get("without")):  # each way the barrier is built
            for name in ("DSJ", "BLP", "D14A", "D15", "D19"):
                a, b = series.get(sc, {}).get(f"{name}/ec"), series.get(without, {}).get(f"{name}/ec")
                if a and b:
                    out["effect_at"].setdefault(way, {}).setdefault(sc, {})[name] = experiment.effect(
                        b, a, exp["effect_from"], exp["effect_to"])
        if way.startswith("qual"):
            for st in exp["station"]:
                if st["quantity"].startswith("stage"):
                    key = f"{st['name']}/{st['quantity']}"
                    meas = measured.get((st["name"], st["quantity"]), {})
                    out["levels"].setdefault(way, {})[key] = {
                        sc["name"]: experiment.compare(series.get(sc["name"], {}).get(key, {}), meas,
                                                       exp["judge_from"], exp["judge_to"]) for sc in exp["scenario"]}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region", type=Path)
    ap.add_argument("--work", action="append", default=[], help="flows=WORK: hydro=... and/or ours=...")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    works = [(k, Path(v)) for k, v in (w.split("=", 1) for w in a.work)]
    res: dict = {}
    for exp in experiment.load(a.region, FILE):
        exp = {**exp, "dir": str(a.region / "experiments" / exp["name"])}
        if exp.get("release"):
            by_way: dict = {}
            for flows, work in works:
                by_way.update(tracer_ways(work, exp, flows))
            other = experiment.read_other_shares(Path(exp["dir"]) / exp["other_model"]["file"])
            res[exp["name"]] = tracer_table(exp, other, by_way)
            print(exp["name"], json.dumps(res[exp["name"]]["against_fdm"]))
        else:
            by_way = {}
            for flows, work in works:
                by_way.update(ways(work, exp, flows))
            samples = experiment.read_sample_values(Path(exp["dir"]) / exp["samples"])
            res[exp["name"]] = barrier_table(exp, by_way, samples)
            for way, rows in res[exp["name"]]["summaries"].items():
                print(exp["name"], way, json.dumps(rows))
            for way, by_sc in res[exp["name"]]["effect_at"].items():
                for sc, eff in by_sc.items():
                    print(exp["name"], way, sc, "barrier's effect (without less with, uS/cm):", json.dumps(eff))
    if a.json:
        a.json.write_text(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
