"""Compare a regional two-site thermal forecast with the same rating held steady."""

from pathlib import Path
import sys

from forecast_region import HERE, collect, read, sample
import regional_trip as prior


def compare(forecast, held):
    """The shared controls and every observed group must agree, including empty years."""
    for key in ("overall", "bands", "leads"):
        def groups(report):
            return [report[key]] if key == "overall" else [report[key][k] for k in sorted(report[key])]

        for a, b in zip(groups(forecast), groups(held), strict=True):
            for g, h in [(a["all"], b["all"]), *((v, b["annual"][y]) for y, v in a["annual"].items())]:
                if g is None or h is None:
                    assert g == h
                else:
                    assert {k: v for k, v in g.items() if k != "temperature"} == {
                        k: v for k, v in h.items() if k != "temperature"
                    }
    failures = list(prior.judge(forecast)["failures"])
    for metric in ("brier", "day_brier"):
        for band, a in forecast["bands"].items():
            b = held["bands"][band]
            target = b["all"]["temperature"][metric]
            if not target or a["all"]["temperature"][metric] > .98 * target:
                failures.append(f"{band} {metric} held improvement")
            wins = sum(1 for y, g in a["annual"].items() if g and
                       g["temperature"][metric] < b["annual"][y]["temperature"][metric])
            if wins < 3:
                failures.append(f"{band} {metric} held annual")
        for day, a in forecast["leads"].items():
            baseline = held["leads"][day]["all"]["temperature"][metric]
            if a["all"]["temperature"][metric] > 1.02 * baseline:
                failures.append(f"day {day} {metric} held regression")
    if abs(forecast["overall"]["all"]["temperature"]["bias"]) > abs(held["overall"]["all"]["temperature"]["bias"]):
        failures.append("bias vs held")
    return dict(passed=not failures, failures=failures)


def decision(studies, coverage):
    assert coverage["qualified"]
    for name, result in studies.items():
        prior.check(result, coverage["methods"][name])
    assert studies["forecast"]["training"] == studies["held"]["training"]
    forecasts = studies["forecast"]["delays"]
    held = studies["held"]["delays"]
    assert set(forecasts) == set(held) == {"2", "6"}
    delays = {d: compare(forecasts[d], held[d]) for d in forecasts}
    return dict(passed=all(g["passed"] for g in delays.values()), delays=delays)


def evaluate(coverage, samples):
    if not coverage["qualified"]:
        return {"unscored": True}
    assert samples[0].keys() == samples[1].keys()
    assert all(v[:2] == samples[1][d][:2] for d, v in samples[0].items())
    studies = {name: prior.evaluate(coverage["methods"][name], selected)
               for name, selected in zip(("forecast", "held"), samples, strict=True)}
    return dict(studies=studies, comparison=decision(studies, coverage))


if __name__ == "__main__":
    eligibility = read(HERE / "coverage.json")
    if len(sys.argv) == 2:
        evidence, samples = collect(Path(sys.argv[1]))
        assert evidence == eligibility
        sample.save(HERE / "scores.json", evaluate(evidence, samples))
    scores = read(HERE / "scores.json")
    assert scores["comparison"] == decision(scores["studies"], eligibility)
    print(scores["studies"]["forecast"]["training"])
    for delay, report in scores["comparison"]["delays"].items():
        print(delay, len(report["failures"]), "failed conditions")
        forecast, held = (scores["studies"][s]["delays"][delay] for s in ("forecast", "held"))
        for band, case in forecast["bands"].items():
            rows = case["all"]
            methods = [rows["flat"], rows["calendar"], held["bands"][band]["all"]["temperature"], rows["temperature"]]
            print(band, rows["trips"], rows["observed"], [[round(r[k], 5) for r in methods]
                                                         for k in ("brier", "day_brier", "expected")])
