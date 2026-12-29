"""Near-coincident surveys at similar discharges. Preserve optional contrasts."""

from itertools import combinations

import numpy as np

from id_location import signed
from id_lock import complete
from id_sections import singleton
from id_sources import WHEATLAND, archive, save


def pairs(items, tol=0.05, hours=2.0, same=True):
    choices = []
    for a, b in combinations(items, 2):
        if (a.visit == b.visit) != same:
            continue
        elapsed = abs(a.t - b.t) / 3600.0
        change = max(a.m.flow, b.m.flow) / min(a.m.flow, b.m.flow)
        if elapsed > hours or change > 1.0 + tol:
            continue
        choices.append((elapsed, change, a.id, b.id, a, b))
    used = set()
    for elapsed, change, _, _, a, b in sorted(choices):
        if not same and ({a.visit, b.visit} & used):
            continue
        used.update((a.visit, b.visit))
        x, y = signed(a.v), signed(b.v)
        if x is None or y is None:
            position = "unknown"
        elif abs(x - y) <= 15.0:
            position = "close"
        elif abs(x - y) > 100.0:
            position = "distant"
        else:
            position = "middle"
        z = np.log([a.m.area / b.m.area, a.m.width / b.m.width])
        diff = [
            np.log(change),
            *abs(z),
            abs(z[0] - z[1]),
            elapsed * 60.0,
            float(a.v.method != b.v.method),
        ]
        yield position, diff, a.visit, b.visit


def report(data):
    ans = {}
    for code in ("all", "close", "middle", "distant", "unknown"):
        which = [r for r in data if code == "all" or r[0] == code]
        if not which:
            ans[code] = {"n": 0}
            continue
        a = np.array([r[1] for r in which])
        ans[code] = {
            "n": len(a),
            "visits": len({v for r in which for v in r[2:]}),
            "median_magnitude_factors": np.exp(np.median(a[:, :4], axis=0)).tolist(),
            "p90_factors": np.exp(np.quantile(a[:, :4], 0.90, axis=0)).tolist(),
            "method_changes": int(a[:, 5].sum()),
            "minutes_p50": np.median(a[:, 4]),
        }
    return ans


def trial(code):
    options = {
        "direct": {},
        "ten_percent": {"tol": 0.10},
        "hour": {"hours": 1.0},
        "other_visits": {"same": False, "hours": 365.0 * 24},
    }
    network = []
    by_site = {}
    for key, records in archive().items():
        eligible = [v for v in singleton(records) if v.v.valid]
        sample = list(pairs(eligible, **options[code]))
        network.extend(sample)
        if records:
            by_site[key] = report(sample)
    return {"network": report(network), "by_site": by_site}


if __name__ == "__main__":
    complete()
    result = {k: trial(k) for k in ("direct", "ten_percent", "hour", "other_visits")}
    save("same-flow", result)
    print(result["direct"]["by_site"][WHEATLAND])
