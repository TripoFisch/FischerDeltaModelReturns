"""Score the fixed variants against matched public observations. No phase fitting."""

import json
import sys
from pathlib import Path

import numpy as np
from analyze import reversal
from circuit import Response, alternatives, as_pair
from components import OMEGA, components, read, screen
from water import CASES, SITES

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "delta_turner_maps_20261230/flow.json"


def evaluate(series, obs, stage):
    mask = np.isfinite(obs + series)
    out = {"paired": int(mask.sum())}
    c = components([series, obs])
    if c is None:
        return out
    a, b = c
    residual = series[mask] - obs[mask]
    if stage:
        residual = residual - residual.mean()
    out.update(
        mae=np.mean(abs(residual)),
        rmse=np.sqrt(np.mean(residual**2)),
        amplitude=abs(a),
        measured_amplitude=abs(b),
        complex_error=abs(a - b),
        delay_min=-np.angle(a * np.conjugate(b)) / (OMEGA * 60),
        correlation=np.corrcoef(series[mask], obs[mask])[0, 1],
    )
    if not stage:
        event = reversal(series, obs)
        out.update(
            matched=event["matched"],
            eligible=event["eligible"],
            model_turns=event["modeled"],
        )
    return out


def scores(water, resp, obs, z, mode, correction=None):
    flux, heads = resp.apply(z, mode) if correction is None else correction
    base = np.exp(1j * OMEGA * np.arange(len(water["clock"])) * 900)
    out = {}
    for site, (channel, feet) in SITES.items():
        k = list(water["codes"]).index(channel)
        f = feet * 0.3048 / water["length"][k]
        q, h = resp.station(flux, heads, k, f)
        out[site] = {
            "flow": evaluate(
                water[site + "q"] + np.real(q * base), obs[site, 20], False
            ),
            "stage": evaluate(
                water[site + "z"] + np.real(h * base), obs[site, 1], True
            ),
            "extra_flow_m3s": abs(q),
            "extra_head_m": abs(h),
        }
    return out


def configurations(resp):
    yield "length", "length", resp.site.roughness, 0
    yield "immobile", "immobile", resp.site.roughness, 0
    # The endpoints of the local Manning interval can coincide with the nominal.
    used = set()
    for name, n in (
        ("existing", resp.site.roughness),
        ("low", resp.low),
        ("high", resp.high),
    ):
        if n not in used:
            for loss in (0, 1):
                yield f"{name}_K{loss}", "fork", n, loss
            used.add(n)


def analyze(folder, turner, geometry, drag):
    prior = json.loads(PRIOR.read_bytes())
    report = {}
    for d in CASES:
        x = dict(np.load(folder / (d + ".npz")))
        if drag == "finite":
            x["abs_flow"] = x["effective"]
        raw, receipts = read(turner, d)
        assert all(prior["receipts"][k] == v for k, v in receipts.items())
        obs, _ = screen(raw, x["clock"])
        resp = Response(x)
        sim = scores(x, resp, obs, resp.z0, "network")
        for site in SITES:
            old = prior["cases"][d]["sites"][site]
            for key, name in (("flow", "q"), ("stage", "stage")):
                got = sim[site][key]
                assert got["paired"] == old[name]["paired"]
                if "delay_min" in got:
                    np.testing.assert_allclose(
                        got["delay_min"], old[name]["delay_minutes"], atol=1e-6
                    )
        vel = components([obs["TRN", 20], obs["TRN", 21]])
        metric = {
            "linearization": drag,
            "finite_fallback_count": int(x["fallback"].sum()),
            "target_fallback": bool(x["fallback"][resp.target]),
            "velocity_area_scale": abs(vel[0] / vel[1]) if vel else None,
            "series_impedance": as_pair(resp.z0),
            "load": as_pair(resp.load),
            "local_roughness": [resp.low, resp.site.roughness, resp.high],
            "solver_head": as_pair(x["head"]),
            "linear_head": as_pair(resp.z0 * resp.q0),
            "relative_head_error": abs(resp.z0 * resp.q0 - x["head"]) / abs(x["head"]),
            "free_node_residual": resp.residual,
            "water": vars(resp.site),
            "n_channels": len(x["codes"]),
            "n_nodes": len(x["boundary"]),
            "flow_component": as_pair(resp.q0),
        }
        variants = {}
        for source, g in geometry.items():
            for name, kind, n, loss in configurations(resp):
                new, parts = alternatives(resp.site, g["paths"], n, loss, kind)
                if new.real <= 0 or new.imag <= 0:
                    raise ValueError("Non-passive fork")
                key = source + "_" + name
                delta = resp.apply(new, "network")[0]
                variants[key] = {
                    "geometry": parts,
                    "impedance": as_pair(new),
                    "continuity_m3s": abs(delta[resp.target]) * resp.residual,
                    "fixed": scores(x, resp, obs, new, "fixed")["TRN"],
                    "network": scores(x, resp, obs, new, "network"),
                }
        report[d] = {"physics": metric, "baseline": sim, "variants": variants}
    return report


def summarize(report):
    out = {}
    for key in next(iter(report.values()))["variants"]:
        out[key] = {}
        for mode in ("fixed", "network"):
            compare = {}
            for site in ["TRN"] if mode == "fixed" else SITES:
                stats = {}
                for kind in ("flow", "stage"):
                    rows = []
                    for case in report.values():
                        base = case["baseline"][site][kind]
                        if "mae" not in base:
                            continue
                        test = case["variants"][key][mode]
                        trial = (test if mode == "fixed" else test[site])[kind]
                        assert trial["paired"] == base["paired"]
                        rows.append((base, trial))
                    if not rows:
                        continue
                    stats[kind] = stats_for(rows, kind)
                compare[site] = stats
            out[key][mode] = compare
    return out


def stats_for(rows, kind):
    vals = {"count": len(rows)}
    for k in (
        "mae",
        "rmse",
        "complex_error",
        "delay_min",
        "amplitude",
        "measured_amplitude",
    ):
        before, after = np.array([[a[k], b[k]] for a, b in rows]).T
        vals[k] = {
            "old_median": np.median(before),
            "new_median": np.median(after),
            "median_change": np.median(after - before),
            "lower_absolute": int(sum(abs(after) < abs(before))),
        }
    vals["joint_phase_complex"] = sum(
        bool(
            abs(b["delay_min"]) < abs(a["delay_min"])
            and b["complex_error"] < a["complex_error"]
        )
        for a, b in rows
    )
    if kind == "flow":
        vals["turns"] = [sum(x[p]["matched"] for x in rows) for p in (0, 1)]
        vals["eligible"] = sum(a["eligible"] for a, b in rows)
        vals["passes"] = bool(
            vals["joint_phase_complex"] >= 5
            and all(
                vals[k]["new_median"] < vals[k]["old_median"] for k in ("mae", "rmse")
            )
            and vals["turns"][1] >= vals["turns"][0]
        )
    return vals


def print_summary(summary):
    for name, scenarios in summary.items():
        for mode, v in scenarios.items():
            f = v["TRN"]["flow"]
            print(
                name,
                mode,
                *[
                    round(float(f[k]["new_median"]), 3)
                    for k in ("delay_min", "amplitude", "complex_error", "mae", "rmse")
                ],
                f["joint_phase_complex"],
                f["turns"],
                f["passes"],
            )


if __name__ == "__main__":
    folder, turner, output = map(Path, sys.argv[1:4])
    drag = sys.argv[4]
    if drag not in ("tangent", "finite"):
        raise ValueError("Unexpected drag")
    report = analyze(
        folder, turner, json.loads((HERE / "paths.json").read_bytes()), drag
    )
    summary = summarize(report)
    (output / "cases.json").write_text(
        json.dumps(report, separators=(",", ":"), allow_nan=False) + "\n"
    )
    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )
    print_summary(summary)
