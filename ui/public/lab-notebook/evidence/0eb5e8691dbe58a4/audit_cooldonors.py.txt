"""Verify paired controls, dropped donor channels, issue limits and sign swaps."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from audit_networklag import validate_inputs
from audit_pointbias import sample
from weather_review import (
    BEFORE,
    contrast,
    decide,
    finish,
    groups,
    load,
    totals,
    validate,
)


def compare(folder, rolling):
    name, reference = ("coolwindow", "rolling") if rolling else ("cooldonors", "day")
    raw = validate(folder, name)
    old = load(ROOT / "coolorder.json")
    ref = load(BEFORE / "pondflux-levels.json")["lead"]
    columns = load(BEFORE / "pondchannels.json")["details"]
    sky = load(ROOT / "skyspan.json")["issues"]
    falls = 0
    for d, row in raw["issues"].items():
        m = row["meta"]
        validate_inputs(m, d)
        assert (
            not m["issued"]
            and not m["thermometer_receipts"]
            and m["rolling"] == rolling
        )
        for h in (0, 4):
            paths = m[str(h)]
            times = paths["clock"]
            assert times["cutoff"] == m["issue"] - h * 3600
            assert (
                times["weather_published"]
                == m["issue"] - sky[d]["margin_s"]
                < m["issue"]
            )
            assert times["support_end"] == m["issue"] + sky[d]["common_s"]
            accepted = {int(i) for i in paths["donors"]}
            assert all(
                times["cutoff"] - 3600 <= v <= times["cutoff"]
                for v in paths["donors"].values()
            )
            for s, v in row["scores"].items():
                t = paths["targets"][s]
                assert times["cutoff"] - 14400 <= t["last"] <= times["cutoff"]
                usable = accepted - {columns[s]["channel"]}
                assert t["min_count"] == len(usable) - 1
                for k in (
                    q
                    for q in raw["methods"]
                    if q.startswith("without_") and q.endswith(str(h))
                ):
                    missing = k[len("without_") : -1]
                    insufficient = len(usable - {columns[missing]["channel"]}) < 3
                    assert (k[:-1] in t["fallback"]) == insufficient
                    falls += int(insufficient)
                for b, y in v.items():
                    if not y:
                        continue
                    forecast = dict(zip(raw["methods"], y[1:], strict=True))
                    prior = dict(
                        zip(
                            old["methods"],
                            old["issues"][d]["scores"][s][b][1:],
                            strict=True,
                        )
                    )
                    assert (
                        abs(forecast["daily" + str(h)] - prior[reference + str(h)])
                        < 1e-8
                    )
                    if not columns[s]["original"]:
                        assert forecast["damped"] == forecast["previous"]
    g = groups(raw)
    out = totals(g)
    for k, v in (
        ("all", "all"),
        ("hour_one", "hour_1"),
        ("day_one", "day_1"),
        ("days_2_7", "days_2_7"),
        ("days_8_14", "days_8_14"),
    ):
        rebuilt = out["earlier"][k]
        assert rebuilt["n"] == ref[v]["n"]
        assert abs(rebuilt["mean"]["previous"] - ref[v]["equal"]["pair"]) < 1e-6
    out["fallbacks"] = falls
    for gr, r in g.items():
        summary = {}
        baseline = r["all"]
        for h in ("0", "4"):
            original = "daily" + h
            matching = "hold" + ("4" if h == "4" else "")
            standard = decide(g, gr, original, matching, "previous")
            previous = sample(
                [u[original] - u["previous"] for u in baseline["launch"].values()]
            )
            omitted = {}
            for m in raw["methods"]:
                if not m.startswith("without_") or m[-1] != h:
                    continue
                ordinary = contrast(baseline, m, "channel", "hold", matching)
                gains = contrast(baseline, m, "previous")
                gate = decide(g, gr, m, matching, "previous")
                passed = (
                    ordinary["dates"] >= 5
                    and ordinary["mean"] < 0
                    and gains["mean"] < 0
                    and gate["passes"]
                )
                omitted[m] = {"common": ordinary, "previous": gains, "passes": passed}
            assert len(omitted) == 6
            paired = contrast(baseline, original, "channel", "hold")
            success = (
                standard["passes"]
                and paired["dates"] >= 5
                and previous["central_95"][1] < 0
                and all(w["passes"] for w in omitted.values())
            )
            summary[h] = {
                "paired": paired,
                "standard": standard,
                "previous": previous,
                "omissions": omitted,
                "passes": success,
            }
        out[gr]["stress"] = summary
    return out


def inspect(folder):
    return compare(folder, False)


if __name__ == "__main__":
    finish("cooldonors", inspect)
