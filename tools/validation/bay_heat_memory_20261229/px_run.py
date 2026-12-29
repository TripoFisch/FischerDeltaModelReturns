"""Lock the earlier choice and report every later comparison without re-tuning."""

import sys

from ri_alert import alerts
from ri_model import criteria, rank, scores, stress
from ri_source import SITES, YEARS, sample

from px_guard import guarded
from px_source import check, read, save


def evaluate(y):
    primary, target = sample(y)
    truth, clean = target[:2]
    output = {}
    for guard in (1, 0, 2):
        dates, pred, audit = guarded(primary, target[-2]["met"], guard)
        report = scores(truth, pred, dates)
        label = f"delay_{guard}"
        output[label] = {
            "checks": criteria(report),
            "scores": report,
            "rank": rank(report),
        }
        if guard == 1:
            save(
                "audit-" + str(y),
                {"days_utc": target[2], "site_order": SITES, "measurements": audit},
            )
            save("alerts-" + str(y), alerts(y, primary, target, pred))
            save("stress-" + str(y), stress(truth, pred, dates, clean))
        if guard != 1:
            output[label]["scores"] = {
                "coverage": report["coverage"],
                "counts": len(audit),
            }
    save("errors-" + str(y), output)
    return output["delay_1"]["rank"]


def training():
    check("pre")

    values = evaluate(2023)
    chosen = min(values, key=lambda k: values[k])
    assert len(values) == 23
    save("selection", {"year": 2023, "loss": values, "chosen": chosen})
    print("Selected", chosen, values[chosen])


def transfer():
    check("chosen")
    selected = read("selection")["chosen"]
    for y in YEARS[1:]:
        evaluate(y)
    items = {}
    for year in YEARS:
        s = read(f"errors-{year}")
        main = s["delay_1"]
        a = read(f"alerts-{year}")["primary"]
        for k, x in main["checks"].items():
            message = a.get(k if k != "base" else "median")
            if message is None:
                continue
            base = main["scores"]["scores"][k]
            items.setdefault(k, {})[str(year)] = {
                "all": base["all"]["error"],
                "last": base["last"]["error"],
                "wins": x["wins"],
                "max_damage": x["max_damage"],
                "full_eligible": x["pass"],
                "alerts_eligible": message["pass"],
                "miss": message["miss"],
                "false": message["false"],
                "warning": message["against"]["median"],
                "clocks": {t: v["checks"][k]["pass"] for t, v in s.items()},
            }

    def passes(k, field):
        return all(items[k][str(y)][field] for y in YEARS[1:])

    daily = [k for k in items if passes(k, "full_eligible")]
    hot = [k for k in items if passes(k, "alerts_eligible")]
    together = [k for k in daily if k in hot]
    save(
        "transfer",
        {
            "chosen": selected,
            "results": items,
            "daily": daily,
            "alerts": hot,
            "both": together,
        },
    )
    print("Daily", daily, "alerts", hot, "both", together)


if __name__ == "__main__":
    if sys.argv[1:] == ["training"]:
        training()
    elif sys.argv[1:] == ["transfer"]:
        transfer()
    else:
        raise RuntimeError("training or transfer")
