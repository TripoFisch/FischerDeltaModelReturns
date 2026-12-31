"""Replay a thermal forcing on original SFBOFS pressure-volume transfers."""

import json
from pathlib import Path

import numpy as np
from acquire import ensure
from audit import save, utc
from heat_kernel import alternatives, compare, fit, solve, sources
from layers import collapse, momentum, property_at, stacked
from march_inputs import parser, prepare, read_property
from surface import read_flux
from transport_check import WINDOWS, digest
from transport_steps import interval

DONORS = {"bay": "bay_all_inside", "pablo": "san_pablo_inside", "east": "transfer_inside"}


def trajectories(p, s, n, counts, net, sun, controls):
    sigma = s.sigma if n > 1 else np.ones(1)
    area = p.g.area
    paths = ("surface", "mixed") if n > 1 else ("surface",)
    matrix = np.concatenate([sources(area, net, sun, sigma, k) for k in paths], axis=1)
    bases = ["salinity", "temperature"] + [
        t + "_" + k for t in paths for k in ("unit", "archive", "solar")
    ]
    prior = {}
    output = []
    for i, (start, end) in enumerate(WINDOWS):
        ctrl = controls[i]
        a, b = 2 * start, 2 * end
        plan = interval(s, start, end)
        plan.counts = counts[a:b]
        initial = read_property(p, start) if n == 1 else property_at(p, n, start)
        original = digest(initial)
        ensure(original == ctrl["initial_sha256"], "changed initial property")
        result = solve(plan, initial, matrix[a:b])
        line = digest(result.values[:2])
        ensure(
            line == ctrl["ledger"]["net"]["final_sha256"], "changed untreated temperature or salt"
        )
        ensure(digest(initial) == original, "changed initial state")
        reduced = collapse(result.values, sigma)
        first = collapse(initial, sigma)[1]
        base = reduced[1]
        variants = {"hold": first, "unheated": base}
        response = {}
        for j, t in enumerate(paths):
            unit, signed, sunrise = reduced[2 + 3 * j : 5 + 3 * j]
            response[t] = (unit, sunrise)
            extra = alternatives(base, unit, signed, sunrise, prior.get(t, {}), int(p.times[start]))
            variants.update({t + "_" + k: v for k, v in extra.items()})
        ensure(all(np.isfinite(v).all() for v in variants.values()), "invalid trajectory")
        # Each candidate was set using earlier signed water/heat and, where
        # specified, only the completed previous interval. Compare it now.
        target = read_property(p, end)
        last = digest(target)
        ensure(last == ctrl["mean_target_sha256"], "different target profile")
        volume = p.V[b]
        scores = compare(first, target[1], variants, p.sites, area, volume)
        summary = {
            k: {"minimum": float(v.min()), "maximum": float(v.max()), "sha256": digest(v)}
            for k, v in variants.items()
        }
        for site, tests in scores.items():
            for label, name in (("hold", "hold"), ("unheated", "net")):
                record = ctrl["scores"][site]["temperature"][name]
                for q in ("volume_rms", "area_rms", "volume_bias"):
                    ensure(abs(tests[label][q] - record[q]) < 1.0e-10, "different support")
        fresh = {}
        # A four-hour result may inform only the immediately following
        # four-hour result. The twelve-hour column never trains any model.
        if end - start == 4 and end < 12:
            for name, (unit, solar) in response.items():
                fresh[name] = {
                    label: fit(p.sites[m], solar, unit, target[1], base, volume, p.times[end])
                    for label, m in DONORS.items()
                }
        output.append(
            {
                "start": utc(p.times[start]),
                "finish": utc(p.times[end]),
                "hours": end - start,
                "steps": result.steps,
                "maximum": result.maximum,
                "initial_sha256": original,
                "control_sha256": line,
                "mean_target_sha256": last,
                "prior": prior,
                "next_period": fresh,
                "summary": summary,
                "ledger": dict(zip(bases, result.budget)),
                "scores": scores,
            }
        )
        print("ended", n, start, end, result.steps, flush=True)
        prior = fresh
    return output


def trial(p, output):
    q, sun, metadata = read_flux(p)
    save(Path(output).with_name("surface.json"), metadata)
    archive = Path(__file__).resolve().parent.parent / "bay_pressure_march_20261231" / "common.json"
    controls = json.loads(archive.read_bytes())
    # Rebuild the common safe time step. Refuse a different clock or field.
    four = stacked(p, momentum(p, 4), True)
    counts = np.maximum(p.counts, four.counts)
    ensure(counts.tolist() == controls["counts"], "changed common steps")
    outcomes = {}
    for n, s in ((1, p), (4, four)):
        outcomes[str(n)] = trajectories(
            p, s, n, counts, q, sun, controls["trials"][str(n)]["windows"]
        )
    return {
        "source": metadata["source"],
        "counts": counts.tolist(),
        "footprints": {k: int(m.sum()) for k, m in p.sites.items() if m.any()},
        "windows": outcomes,
    }


if __name__ == "__main__":
    opts = parser().parse_args()
    save(opts.out, trial(prepare(opts), opts.out))
