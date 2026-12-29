"""Additional coverage and exclusion checks for the frozen thermal experiments."""

import json
import numpy as np
from thermal_years import inputs, plateau, sun, set_year, HERE, put, EXTRA


def audit(year):
    groups, raw = inputs()
    if year != 2026:
        with np.load(HERE / f"weather-{year}.npz") as z:
            raw = {s: z[s] for s in raw}
    scores = json.loads((HERE / f"transfer-{year}-scores.json").read_text())
    prior = json.loads((HERE / f"transfer-{year}-summary.json").read_text())
    set_year(year)
    alerts = {}
    for n in (3, 6, 12):
        alerts[str(n)] = [
            [int(t), s]
            for t in sun.ISSUES
            for s, a in raw.items()
            if plateau(a, t, count=n) is not None
        ]
    checked = {}
    for group, names in groups.items():
        data = scores[group]
        support = data["all"]["all"]["days"]
        possible = len(sun.ISSUES) * len(names) * 14
        minimum = min(prior["starts"][s] for s in names)
        methods = {}
        for method in EXTRA:
            old = prior["summary"][method][group]
            omit = old["largest"]
            parts = [data["sites"][s]["all"] for s in names if s != omit]
            n = sum(x["days"] for x in parts)

            def rms(key):
                return np.sqrt(
                    sum(p["days"] * p["daily"][key]["rms"] ** 2 for p in parts) / n
                )

            baseline = rms("guard")
            new = rms(method)
            np.testing.assert_allclose(
                n * (baseline**2 - new**2), old["sse_without"], atol=1.0e-8
            )
            methods[method] = dict(
                omitted=omit,
                n=n,
                guard=baseline,
                proposed=new,
                percent=100 * (new / baseline - 1),
            )
        print(year, group, minimum, support, possible, len(names))
        checked[group] = dict(
            days=support,
            possible=possible,
            sites=len(names),
            min_starts=minimum,
            except_largest=methods,
        )
    print(year, [len(x) for x in alerts.values()])
    return dict(alarms=alerts, groups=checked)


if __name__ == "__main__":
    put("transfer-audit.json", {str(y): audit(y) for y in (2024, 2025, 2026)})
