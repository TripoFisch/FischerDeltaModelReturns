"""Partition signed conductivity flux at each measured section, using existing replays."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PORTS = HERE.parent / "bay_fork_pressure_20261228"
GAUGES = HERE.parent / "bay_tidal_flux_20261228"
CASES = ("sep03", "oct03", "nov02", "nov19")
HOURS = (25, 12.5, 50)
STATION = "Old R at Bacon Island"


def verify():
    for name, digest in json.loads((HERE / "inputs.json").read_bytes())[
        "files"
    ].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name


def close(left, right, gross):
    assert abs(left - right) <= max(1e-5, gross * 1e-10), (left, right, gross)


def split(row, reference):
    """Return transport into a node. The common volume carries only the contrast."""
    enter, load, leave, export = map(float, row)
    assert min(enter, leave, load, export) >= 0
    assert (enter > 0 or load == 0) and (leave > 0 or export == 0)
    incoming = load / enter if enter else 0.0
    outgoing = export / leave if leave else 0.0
    paired = min(enter, leave) * (incoming - outgoing)
    water = enter - leave
    advected = water * (incoming if water >= 0 else outgoing)
    raw = load - export
    close(paired + advected, raw, load + export)
    net = {"water": water, "paired": paired, "advected": advected, "raw": raw}
    if reference is not None:
        excess = raw - water * reference
        residual = advected - water * reference
        close(excess, paired + residual, load + export + abs(reference * water))
        net.update(residual=residual, excess=excess)
    return net


def blocks(keys, flux, measured, hours):
    """Group 5-minute fluxes into the same intervals as 15-minute observations."""
    width = int(hours * 4)
    out = []
    for a in range(0, len(measured), width):
        b = min(a + width, len(measured))
        sample = measured[a:b]
        n = int(np.isfinite(sample).sum())
        reference = float(np.nanmean(sample)) if n else None
        # Positive at 106 means into the reach, reversing the two node signs.
        ports = {}
        for (node, reach), row in zip(
            keys, flux[3 * a : 3 * b, :, :4].sum(0), strict=True
        ):
            if reach == 106:
                row = row[[2, 3, 0, 1]]
            ports[f"{node}/{reach}"] = split(row, reference)
        out.append(
            {
                "from_h": a / 4,
                "to_h": b / 4,
                "n": n,
                "reference": reference,
                "ports": ports,
            }
        )
    return out


def totals(windows):
    """Show full raw transport separately from the intervals with a reference."""
    supported = [w for w in windows if w["n"]]
    assert supported
    result = {}
    for k in windows[0]["ports"]:

        def total(group, field, key=k):
            return sum(w["ports"][key][field] for w in group)

        result[k] = {
            "duration_h": sum(w["to_h"] - w["from_h"] for w in supported),
            "observations": sum(w["n"] for w in supported),
            **{
                f"all_{f}": total(windows, f)
                for f in ("water", "paired", "advected", "raw")
            },
            **{
                f: total(supported, f)
                for f in ("water", "paired", "residual", "excess")
            },
        }
    return result


def run(case):
    label = case + "-river"
    record = json.loads((GAUGES / (label + ".json")).read_bytes())
    previous = json.loads((PORTS / "scores.json").read_bytes())[label]
    names = record["runs"]["control"]["stations"]
    assert names == previous["stations"]
    j = names.index(STATION)
    with (
        np.load(GAUGES / (label + ".npz")) as gauge,
        np.load(PORTS / (case + "-supply.npz")) as supply,
        np.load(PORTS / (label + ".npz")) as original,
    ):
        observed = gauge["actual"][:, j]
        prediction = supply["y"][:, j]
        held = gauge["baselines"][j, 0]
        np.testing.assert_array_equal(original["control"], supply["y"])
        np.testing.assert_array_equal(gauge["t"], supply["t"])
        np.testing.assert_array_equal(
            gauge["t"], record["warm"]["origin"] + np.arange(1, len(observed) + 1) * 900
        )
        keys, flux = supply["keys"], supply["ports"]
    assert flux.shape == (3 * len(observed), len(keys), 6) and np.isfinite(flux).all()
    matched = np.isfinite(observed)
    old = previous["bands"][STATION]["0-336"]
    scores = {"n": int(matched.sum()), "available": len(matched)}
    assert old["n"] == scores["n"]
    for kind, model in [("hold", held), ("control", prediction)]:
        error = (model - observed)[matched]
        scores[kind] = float(np.sqrt(np.mean(error**2)))
        close(scores[kind], old[kind]["rms"], scores[kind])
    parts = {}
    for h in HOURS:
        windows = blocks(keys, flux, observed, h)
        parts[str(h)] = totals(windows)
        if h == 25:
            detail = windows
        for (node, reach), sums in zip(keys, flux[:, :, :4].sum(0), strict=True):
            f = parts[str(h)][f"{node}/{reach}"]
            sign = -1 if reach == 106 else 1
            close(f["all_raw"], sign * (sums[1] - sums[3]), sums[1] + sums[3])
            close(f["all_water"], sign * (sums[0] - sums[2]), sums[0] + sums[2])
    return {"station": scores, "totals": parts, "blocks25": detail}


def assess(data):
    tests = [x for case in data.values() for x in case["totals"].values()]
    assert len(tests) == 12
    return {
        port: {
            "positive": sum(x[port]["excess"] > 0 for x in tests),
            "exchange": sum(
                abs(x[port]["paired"]) > abs(x[port]["residual"]) for x in tests
            ),
        }
        for port in tests[0]
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    verify()
    records = {case: run(case) for case in CASES}
    data = {"cases": records, "robustness": assess(records)}
    output = HERE / "balance.json"
    if parser.parse_args().check:
        assert json.loads(output.read_bytes()) == data
    else:
        output.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print(data["robustness"])
