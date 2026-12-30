"""Extract gauge-aligned flow at seven fixed starts, sediment only when forced.

Inputs are trusted local hydraulic caches from the earlier studies. Never
deserialize a downloaded or externally supplied file.
"""

import hashlib
import json
import pickle
import sys
from pathlib import Path

import numpy as np
from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_plugins.transport.observation import channel_location
from fdmr_runner import delta

SIB = Path(__file__).resolve().parent.parent
ROOT = SIB.parents[1]
WIRED = SIB / "delta_quality_paths_20261230/wired.json"
SEPT = SIB / "delta_bed_heat_20261230/september.json"
DATES = ("08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19")


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def extract(w, september, out, date):
    if date not in DATES:
        raise ValueError("Not an approved origin")
    if date == "09-18":
        ref = json.loads(SEPT.read_bytes())
        source = september / oq.INPUT
        folder = september
        expected = ref["input_sha256"]
    else:
        ref = json.loads(WIRED.read_bytes())[date]
        folder = w if date == "11-19" else w / date
        source = folder / "wired" / oq.INPUT
        expected = ref["checks"]["operated_quality"]["inputs_sha256"]
    if digest(source) != expected:
        raise ValueError("Changed inputs")
    path = folder / "network.pickle"
    sha = digest(path)
    if "Private cache " + sha not in (folder / "water.log").read_text():
        raise ValueError("Different hydraulic inputs")
    with path.open("rb") as f:
        g, water, ch, z = pickle.load(f)
    data = json.loads(source.read_bytes())
    clock = oq.clock_of(g, water)
    issue = ref["origin"]
    if (
        data["issue"] != issue
        or not np.all(np.diff(clock) == 300)
        or issue not in clock
    ):
        raise ValueError("Time alignment")
    cfg = delta.load(ROOT / "regions/sf-bay-delta")
    checks = cfg["sediment_checks"]
    if {s["site"] for s in checks} & {s["site"] for s in cfg["sediment"]["water"]}:
        raise ValueError("Input cannot be treated as a test series")
    times = clock[(clock % 900 == 0) | (clock == clock[0])]
    ids = np.searchsorted(clock, times)
    if times[0] != clock[0] or times[-1] > issue + 14 * 86400:
        raise ValueError("Unexpected time limits")
    positions, flows, slots = {}, [], []
    for spec in checks:
        k = g.channel_ids.index(spec["channel"])
        _, x = channel_location(g.net, k, spec["distance"] * 0.3048, "channel_cell")
        ratio = float(x / g.net.length[k])
        if not 0 <= ratio <= 1:
            raise ValueError("Station outside channel")
        positions[spec["site"]] = {"channel": spec["channel"], "fraction": ratio}
        # Retained hydraulics contain the channel end flows averaged over the
        # five-minute solver step ending at this instant. No stage proxy.
        left, right = water.flow[ids, k, :].astype(float).T
        flows.append(left + ratio * (right - left))
        slots.append(k)
    output = {
        "issue": issue,
        "times": times,
        "flows": np.column_stack(flows),
        "sites": list(positions),
    }
    summary = {
        "issue": issue,
        "last": int(times[-1]),
        "input_sha256": expected,
        "water_sha256": sha,
        "sites": positions,
        "sediment": None,
    }
    if data["ssc"] is not None:
        inputs = oq.forcing(data, cfg, "ssc", g, clock)
        sections = oq.surface_exchange.sections(ch, z, water)
        layer, budget = oq.carry(
            "ssc", g, water, times, sections, inputs, first=1, checks=checks
        )
        prior = ref["checks"]["operated_quality"]["ssc"]
        for key in ("mass_start", "mass_end", "in", "out", "exchange", "bed_kg"):
            np.testing.assert_allclose(budget[key], prior[key], rtol=1e-10, atol=1e-6)
        if budget["relative_error"] > 1e-7:
            raise ValueError("Sediment closure")
        output["ssc"] = layer.channels[:, slots]
        summary["sediment"] = {
            "relative_error": budget["relative_error"],
            "channel_sha256": hashlib.sha256(
                layer.channels.astype("<f4").tobytes()
            ).hexdigest(),
        }
    np.savez(out / (date + ".npz"), **output)
    (out / (date + ".json")).write_text(json.dumps(summary, indent=2) + "\n")
    print(date, "has sediment", bool(summary["sediment"]), len(times), flush=True)


if __name__ == "__main__":
    extract(*map(Path, sys.argv[1:4]), sys.argv[4])
