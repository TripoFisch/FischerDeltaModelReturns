"""Verify launch safeguards on common fresh and four-hour-late matches."""

from compare import GROUPS, REACH, ROLL, ROOT, avg, contrast, group_stats, load, sample

PRIOR = load(ROOT / "jointclock.json")
WATER = load(ROOT / "jointlag.json")
BANDS = ("all", "day_one", "days_8_14", "changes")


def validate(raw, h, methods):
    assert (
        raw["archive"] == PRIOR["archive"]
        and raw["issues"].keys() == PRIOR["issues"].keys()
    )
    assert raw["methods"] == ["channel", "hold", "rolling", "joint", "volume", *methods]
    table = {"methods": raw["methods"], "issues": {}}
    fresh = {}
    for d, q in raw["issues"].items():
        source = PRIOR["issues"][d]
        assert (
            q["issue"] == source["issue"]
            and q["receipt"] == source["receipt"]
            and q["sites"].keys() == source["sites"].keys()
        )
        scores = {}
        for s, v in q["sites"].items():
            ref = source["sites"][s]
            clock = ref["scores"][h]
            z = v[h]["scores"]
            assert (
                v[h]["latest"] == ref["notes"][h]["last"] <= q["issue"] - 3600 * int(h)
            )
            assert set(z) == set(BANDS)
            for b, row in z.items():
                old = WATER["issues"][d]["sites"][s]["scores"]["band"][b]
                assert (
                    row[0] == old[0]
                    and len(row) == 1 + len(raw["methods"])
                    and min(row[1:]) >= 0
                )
                assert abs(row[1] - old[1]) < 1e-9
            assert (
                max(
                    abs(a - b)
                    for a, b in zip(
                        z["all"][:6],
                        [ref["n"], ref["channel"], clock[0], *clock[1]],
                        strict=True,
                    )
                )
                < 1e-8
            )
            if s in REACH["issues"][d]["new"]:
                fresh.setdefault(s, {})[d] = dict(
                    zip(raw["methods"], z["all"][1:], strict=True)
                )
            else:
                scores[s.removeprefix("cdec:")] = z
        assert scores.keys() == ROLL["issues"][d]["scores"].keys()
        table["issues"][d] = {"scores": scores}
    return table, fresh


def one_clock(raw, h, modes):
    table, fresh = validate(raw, h, modes)
    extra = {}
    for s, items in fresh.items():
        extra[s] = {
            "n": len(items),
            "mean": avg(list(items.values())),
            "paired": {
                k: sample([row[k] - row["rolling"] for row in items.values()])
                for k in modes
            },
        }
    report = {"new": extra}
    for group in ("earlier", "additional", "fixed"):
        g = {b: group_stats(table, group, b) for b in BANDS}
        assert g["all"]["n"] == GROUPS[group]["comparisons"]["all"]["n"]
        a = g["all"]
        tests = {}
        for k in modes:
            both = contrast(a, k, "hold", "channel")
            previous = contrast(a, k, "rolling", "joint")
            paired = {
                key: sample([row[k] - row[key] for row in a["launch"].values()])
                for key in ("rolling", "joint", "channel", "hold")
            }
            gates = {
                "joint": both["mean"] < 0
                and both["dates"] >= 5
                and both["stations"] * 2 > len(a["site"]),
                "omission": max(both["site_omission"], both["date_omission"]) < 0,
                "previous": previous["mean"] < 0
                and max(previous["date_omission"], previous["site_omission"]) < 0,
                "late": contrast(
                    g["days_8_14"], k, "hold", "channel", "rolling", "joint"
                )["mean"]
                < 0,
                "changes": contrast(
                    g["changes"], k, "hold", "channel", "rolling", "joint"
                )["mean"]
                < 0,
                "range": all(x["central_95"][1] < 0 for x in paired.values()),
            }
            tests[k] = {
                "joint": both,
                "previous": previous,
                "launch": paired,
                "conditions": gates,
                "passes": all(gates.values()),
            }
        report[group] = {
            "tests": tests,
            "site": a["site"],
            "launch": a["launch"],
            "bands": {b: g[b]["mean"] for b in BANDS},
        }
    return report


def assess(raw, modes):
    return {h: one_clock(raw, h, modes) for h in ("0", "4")}
