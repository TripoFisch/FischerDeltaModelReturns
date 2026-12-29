"""Test on the two later summers, including the earlier disjoint extension."""

from rr_band import bands
from rr_data import MODES, prepare, sample
from rr_gate import rule
from rr_metrics import alerts, groups, previous, scores
from rr_model import expect, hours
from rr_source import check, read, save


def evaluate(y, params, errors):
    raw = prepare(y)
    x, z, counts = sample(y, raw, "main")
    pred, n = expect(x, params)
    ix = groups(len(x["start"]))
    full = ix["full"]
    table = {k: scores(z, pred, i) for k, i in ix.items()}
    reference = previous(y, table["prior"])
    # Warning statistics require complete measured days.
    h = hours(x, pred)
    event = {k: alerts(z, h, ix[k]) for k in ("full", "prior", "spaced", "late")}
    profiles = {
        k: alerts(z, hours(x, pred, k), full) for k in ("flat", "average", "range")
    }
    perturb = {
        "clean": {
            "temperature": scores(z, pred, full, True),
            "alarm": alerts(z, h, full, clean=True),
        }
    }
    for offset in (-0.3, 0.3):
        perturb[f"target{offset}"] = {
            "temperature": scores(z | {"daily": z["daily"] + offset}, pred, full),
            "alarm": alerts(z, h, full, offset),
        }
    for k in MODES[1:]:
        f, m, coverage = sample(y, raw, k)
        p, ready = expect(f, params)
        perturb[k] = {
            "availability": ready,
            "coverage": coverage,
            "temperature": scores(m, p, full),
            "alarm": alerts(m, hours(f, p), full),
        }
    interval = bands(z, pred, errors)
    tests = rule(table, reference, perturb, event["full"], interval)
    save(
        f"coverage-{y}",
        {"initial": n, "hours": counts, "issue": x["start"], "admitted": x["valid"]},
    )
    save(f"temperature-{y}", table)
    save(f"reference-{y}", reference)
    save(f"exposure-{y}", event)
    save(f"profiles-{y}", profiles)
    save(f"stress-{y}", perturb)
    save(f"bands-{y}", interval)
    print(y, n, "passing", [k for k, v in tests.items() if v["pass"]])
    return tests


if __name__ == "__main__":
    check("chosen")
    fit = read("forecast")
    assert fit["year"] == 2023
    results = {
        str(y): evaluate(y, fit["parameters"], read("residuals")) for y in (2024, 2026)
    }
    save("results", {"selected": fit["selected"], "years": results})
