"""Review all cases with the standard library, without private station records."""

import json
import sys
from pathlib import Path
from statistics import median

DAYS = ("08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19")


def pool(rows):
    n = sum(r["n"] for r in rows)
    if not n:
        return {}
    return {
        "n": n,
        "rmse": (sum(r["n"] * r["rmse"] ** 2 for r in rows if r["n"]) / n) ** 0.5,
        "mae": sum(r["n"] * r["mae"] for r in rows if r["n"]) / n,
    }


def review(root):
    data = [json.loads((root / (d + ".json")).read_bytes()) for d in DAYS]
    for day, r in zip(DAYS, data, strict=True):
        assert day == r["day"]
        assert (
            r["identity"] < 1e-7
            and r["continuity"] < 1e-7
            and r["head_residual"] < 1e-8
        )
    print(
        "Peak identity / continuity / head error",
        *(max(r[k] for r in data) for k in ("identity", "continuity", "head_residual")),
    )
    print(
        "Level range",
        min(r["stages"][0] for r in data),
        max(r["stages"][1] for r in data),
    )
    alltests = [v["tests"] for v in data]
    sites = alltests[0]["identity"]["stations"]
    print("Hold at issue or latest reading in previous day, dates, pairs, flow RMSE")
    for s in sites:
        z = [a["hold"][s]["score"] for a in data if s in a["hold"]]
        value = pool(z)
        print(
            s,
            len(z),
            value.get("n", "-"),
            round(value.get("rmse", 0), 3) if value else "-",
        )
    print(
        "Mode | Turner MAE RMSE | median absolute lag min | flow wins | max site ratio | rising and falling wrong/total, gross ratio | pass"
    )
    reference = {}
    details = []
    for name in alltests[0]:
        fits = {}
        for site in sites:
            for kind in ("flow", "stage"):
                obs = [r[name]["stations"][site][kind] for r in alltests]
                aggregate = pool(obs)
                if not aggregate:
                    continue
                fits[site, kind] = aggregate
                if name == "identity":
                    reference[site, kind] = aggregate["rmse"]
                details.append(
                    (
                        site,
                        kind,
                        name,
                        aggregate["n"],
                        f"{aggregate['mae']:.6f}",
                        f"{aggregate['rmse']:.6f}",
                        f"{aggregate['rmse'] / reference[site, kind]:.6f}",
                    )
                )
        ratio = max(f["rmse"] / reference[k] for k, f in fits.items())
        trn = fits["TRN", "flow"]
        q = [a[name]["stations"]["TRN"]["flow"] for a in alltests]
        base = [a["identity"]["stations"]["TRN"]["flow"] for a in alltests]
        win = sum(v["rmse"] < b["rmse"] for v, b in zip(q, base, strict=True) if v["n"])
        delay = median(abs(v["delay"]) for v in q if "delay" in v)
        pulse = alltests[4][name]["passage"]
        gates = [pulse[k] for k in ("rising", "falling_or_steady")]
        tides = all(
            v["wrong"] / v["n"] <= 0.1 and 0.8 <= v["gross"] <= 1.2 for v in gates
        )
        if name == "identity":
            mae0 = trn["mae"]
            phase0 = delay
            assert (
                gates[0]["wrong"] == 145
                and gates[0]["n"] == 278
                and gates[1]["wrong"] == 8
            )
        valid = (
            trn["mae"] < mae0
            and trn["rmse"] < reference["TRN", "flow"]
            and delay < phase0
            and win >= 5
            and ratio <= 1.01
            and tides
        )
        print(
            name,
            *(f"{v:.5f}" for v in (trn["mae"], trn["rmse"], delay)),
            win,
            f"{ratio:.5f}",
            *(f"{v['wrong']}/{v['n']} {v['gross']:.3f}" for v in gates),
            valid,
        )
    print(
        "Mode | range of original volume ratios | peak perturbation in m | opposing steps"
    )
    for name in alltests[0]:
        rows = [r[name] for r in alltests]
        print(
            name,
            round(min(a["area_inventory"][0] for a in rows), 4),
            round(max(a["area_inventory"][2] for a in rows), 4),
            round(max(a["peak_extra_head"] for a in rows), 6),
            sum(a["opposite"] for a in rows),
        )
    print("Station quantity mode pairs MAE RMSE ratio")
    for r in sorted(details):
        print(*r)


if __name__ == "__main__":
    review(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
