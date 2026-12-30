"""Verify recovery of common samples regardless of flow or irradiance."""

from weather_review import GROUPS, avg

FLOW = ("forward", "reverse", "zero")
SUN = ("illuminated", "dark")


def checkparts(raw):
    methods = raw["methods"]
    for entry in raw["issues"].values():
        for item in entry["sites"].values():
            row = item["scores"]["band"]["all"]
            phase = item["phases"]
            for labels in (SUN, FLOW):
                selected = [phase[k] for k in labels if phase[k] is not None]
                assert sum(p[0] for p in selected) == row[0]
                assert all(p[0] > 0 and len(p) == len(methods) + 1 for p in selected)
                for j, e in enumerate(row[1:], 1):
                    assert (
                        abs(sum(p[j] ** 2 * p[0] for p in selected) / row[0] - e**2)
                        < 1e-8
                    )


def rows(raw, g):
    if g == "new":
        registered = {
            "cdec:" + s for c in ("earlier", "additional") for s in GROUPS[c]["sites"]
        }
        return {
            d: {s: item for s, item in q["sites"].items() if s not in registered}
            for d, q in raw["issues"].items()
        }
    return {
        d: {
            s: item
            for s, item in q["sites"].items()
            if s.removeprefix("cdec:") in GROUPS[g]["sites"]
        }
        for d, q in raw["issues"].items()
    }


def totals(raw, g):
    sites = rows(raw, g)
    out = {}
    for phase in (*FLOW, *SUN):
        values = {}
        count = 0
        for d, cells in sites.items():
            entered = [p for item in cells.values() if (p := item["phases"][phase])]
            if entered:
                count += sum(p[0] for p in entered)
                values[d] = avg(
                    [dict(zip(raw["methods"], p[1:], strict=True)) for p in entered]
                )
        if count:
            out[phase] = {
                "n": count,
                "launches": len(values),
                "mean": avg(list(values.values())),
            }
    return out


def phases(raw):
    checkparts(raw)
    return {g: totals(raw, g) for g in ("earlier", "additional", "fixed", "new")}
