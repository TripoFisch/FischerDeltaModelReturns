"""Evaluate paired gauges and channel-level diagnostics without a rival solver claim."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np

from additional import HERE, PREVIOUS, WIDE, levels, sf, sites
import judge


def field(previous, stage, gate, folder, case, proof):
    meta, _, observed, _, _ = judge.check_inputs(case, previous, stage, gate)
    observed.pop("MRZ")
    review = {}
    for site in WIDE:
        observed[site], _, review[site] = levels.field(None, folder/"gauges", proof, case, site, meta)
    sf.require(set(observed) == set(sites()) | {"flow"}, "incomplete panel")
    return observed, review


def tally(rows):
    supported = [r for r in rows if r["qualified"]]
    if not supported:
        return dict(n=0)
    a, b = np.array([[r["control"], r["direct"]] for r in supported]).T
    centres = np.array([[r["control_shape"], r["direct_shape"]] for r in supported])
    return dict(n=len(a), records=int(sum(r["samples"] for r in supported)), control=float(np.mean(a)),
                direct=float(np.mean(b)), control_shape=float(np.mean(centres[:, 0])),
                direct_shape=float(np.mean(centres[:, 1])), gain_pct=float(100*(1-np.mean(b)/np.mean(a))),
                improved=int((b < a).sum()), wins5=int((b < .95*a).sum()), losses5=int((b > 1.05*a).sum()),
                worst_increase=float(np.max(b-a)))


def row(case, site, obs, measurements):
    summary = dict(case=case, site=site, samples=int(np.isfinite(obs).sum()))
    for name in ("control", "direct"):
        values = measurements[site+"_"+name]
        m = judge.metric(case, site, name, obs, values)
        summary.update(qualified=m["qualified"], hours=m["hours"], expected=m["expected"])
        if not m["qualified"]:
            continue
        summary[name] = m["rms"]
        summary[name+"_shape"] = m["centred"]
        summary[name+"_bias"] = m["bias"]
        summary[name+"_m2_min"] = m.get("m2_min")
        if site != "flow":
            halves = judge.half_tide(obs, values)
            for k, tide in halves.items():
                summary[name+"_"+k] = tide["rms"]
    return summary


def store_csv(file, rows):
    columns = list(dict.fromkeys(k for r in rows for k in r))
    with file.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def score(previous, stage, gate, root, folder, out):
    proof = sf.read(HERE/"field.json")
    sf.require(sf.digest(root/"field.json") == sf.digest(HERE/"field.json") and proof["locations"] == sites(),
               "archived gauges")
    study = dict(runs={}, quality={}, change={}, source=sf.digest(HERE/"field.json"))
    panel = []
    by_channel = []
    first = None
    for case in sf.CASES:
        f = folder/case/"pair.npz"
        rec = sf.read(folder/case/"receipt.json")
        sf.require(rec["code"] == sf.digest(HERE/"transmit.py") and rec["source"] == sf.digest(
            PREVIOUS/"weather-lock.json") and rec["paired"] == sf.digest(f), "trial receipt")
        study["runs"][case] = rec
        times = sf.read(sf.SUGAR/"hydro-lock.json")["runs"][case]
        observed, qc = field(previous, stage, gate, root, case, proof)
        study["quality"][case] = qc
        with np.load(f) as data:
            samples = {k: data[k] for k in data.files}
        np.testing.assert_array_equal(samples["time"], np.arange(times["issue"]+900, times["end"]+1, 900))
        for site, y in observed.items():
            panel.append(row(case, site, y, samples))
        if case == "nov19":
            _, _, _, original, _ = judge.check_inputs(case, previous, stage, gate)
            residuals = {k: float(np.max(abs(samples[k+"_control"] - original[k]["sturgeon"])))
                         for k in (*levels.GAUGES, "flow")}
            study["control_rounding_max"] = residuals
            sf.require(rec["runs"]["direct"]["original_match"], "pressure trace mismatch")
        channels = samples["channels"]
        if first is None:
            first = channels
        np.testing.assert_array_equal(channels, first)
        nr = int(samples["count"][0])
        keys = ("volume_mean_m3", "volume_peak_m3", "discharge_mean_m3s", "discharge_peak_m3s",
                "signs", "signs_over_one", "eligible")
        for i, channel in enumerate(channels):
            by_channel.append(dict(case=case, channel=channel, steps=nr, **{k: samples[k][i].item() for k in keys}))
        study["change"][case] = dict(channels=len(channels), end_steps=2*len(channels)*nr,
                                     signs=int(samples["signs"].sum()), signs_over_one=int(samples["signs_over_one"].sum()),
                                     eligible=int(samples["eligible"].sum()), mean_m3s=float(samples["discharge_mean_m3s"].mean()),
                                     peak_m3s=float(samples["discharge_peak_m3s"].max()),
                                     mean_vol_m3=float(samples["volume_mean_m3"].mean()),
                                     peak_vol_m3=float(samples["volume_peak_m3"].max()))
    heights = [r for r in panel if r["site"] != "flow"]
    study["sites"] = {site: tally([r for r in panel if r["site"] == site]) for site in (*sites(), "flow")}
    study["starts"] = {case: tally([r for r in heights if r["case"] == case]) for case in sf.CASES}
    study["stages"] = tally(heights)
    study["panel"] = dict(south=tally([r for r in heights if r["site"] in levels.GAUGES]),
                          interior=tally([r for r in heights if r["site"] in ("MAL","RVB")]),
                          additional=tally([r for r in heights if r["site"] in WIDE]))
    study["reversals"] = {}
    for name in ("rising", "falling"):
        common = [r for r in heights if r["qualified"] and "control_"+name in r and "direct_"+name in r]
        study["reversals"][name] = {k: float(np.mean([r[k+"_"+name] for r in common])) for k in ("control", "direct")}
    study["warnings"] = [site for site, stats in study["sites"].items() if stats["n"] >= 3 and stats["gain_pct"] < -5]
    out.mkdir(exist_ok=False)
    store_csv(out/"gauge-errors.csv", panel)
    store_csv(out/"channel-changes.csv", by_channel)
    sf.write(out/"network.json", study)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("previous", "stage", "gate", "root", "folder", "out"):
        p.add_argument(name, type=Path)
    score(**vars(p.parse_args()))
