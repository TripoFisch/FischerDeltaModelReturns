"""Two independent prior-only challenges of the nearest pair rule."""
import csv
from math import sqrt


def more(method, observations, sign):
    if method == "through":
        # This result will be used only on supported paths.
        return sign * min(abs(r["whole"]["bias"]) for r in observations), "agreement"
    if method != "persistence":
        raise ValueError(method)
    if any(len(stamp) != 5 for stamp in observations):
        return 0., "missing lead"
    remaining = []
    for stamp in observations:
        for r in stamp.values():
            centered = sqrt(max(0., r["rmse"]**2 - r["bias"]**2))
            remaining.append(sign*r["bias"] - centered)
    assert len(remaining) == 20
    lower = min(remaining)
    if lower <= 0:
        return 0., "not persistent"
    return sign*lower, "persistent"


def through(graph, folder):
    distances = {s: {} for s in graph}
    with (folder / "aligned-edges.csv").open() as f:
        for r in csv.DictReader(f):
            if r["case"] == "aug19" and r["metric"] == "path":
                distances[r["target"]][r["donor"]] = float(r["path_m"])
    result = {}
    eps = .01
    for s, pair in graph.items():
        a, b = [p["site"] for p in pair]
        via = sum(p["path_m"] for p in pair)
        known = [distances[i][j] for i, j in ((a,b), (b,a)) if j in distances[i]]
        if known:
            assert max(known)-min(known) < eps
            lower = max(known)
            why = "through" if via-lower<=eps else "off route"
        else:
            assert all(len(distances[i]) == 3 for i in (a,b))
            lower = max(max(distances[i].values()) for i in (a,b))
            why = "bound forces through" if via-lower<=eps else "unknown"
        assert lower <= via+eps
        result[s] = dict(routing=why, supported=why in ("through","bound forces through"),
                         lower_m=lower, via_m=via)
    return result
